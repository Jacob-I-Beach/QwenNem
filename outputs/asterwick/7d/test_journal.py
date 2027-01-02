"""Exercise the trust boundaries, not just the demonstration's happy path."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import itertools
import json
import sqlite3
import subprocess
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from journal import Journal, Refused, next_step, wire
from continuity import MAIN
from replay import recorded


class History(TestCase):
    def setUp(self):
        self.store=self.enterContext(closing(Journal(":memory:")))
        self.version=self.store.create("a","b",**MAIN)
        self.op=dict(revision=1,target="dispatch.txt",desired="ASH")

    def send(self,kind,**payload):
        self.version=self.store.change("a","b",self.version,kind,self.version[1]+1,**payload)

    def prep(self):
        self.send("observe",revision=1,target="dispatch.txt",generation="zero",value=None)
        self.send("approve",**self.op,grant="one",expires=10)

    def perform(self):
        self.send("dispatch",**self.op,generation="zero",grant="one")

    def test_expiry_and_scoped_grant(self):
        self.prep()
        self.assertEqual(self.store.context("a","b",10)["next"],"review")
        for wrong in [dict(target="sibling"),dict(desired="ASH\n"),dict(revision=True),
                      dict(grant="stale"),dict(generation="different")]:
            with self.assertRaises(Refused):
                self.send("dispatch",**{**self.op,"generation":"zero","grant":"one",**wrong})
        with self.assertRaises(Refused):
            self.store.change("a","b",self.version,"dispatch",10,**self.op,grant="one",generation="zero")
        self.assertEqual(self.store.view("a","b")[0],self.version)

    def test_repeated_read_preserves_only_exact_version(self):
        self.prep()
        self.send("observe",revision=1,target="dispatch.txt",generation="zero",value=None)
        self.assertEqual(self.store.context("a","b",5)["next"],"propose")
        self.send("observe",revision=1,target="dispatch.txt",generation="next",value=None)
        with self.assertRaises(Refused):
            self.perform()
        self.assertEqual(self.store.context("a","b",6)["next"],"review")
        with self.assertRaises(Refused):
            self.send("approve",**self.op,grant="one",expires=100)

    def test_source_change_pending_and_delayed_receipt(self):
        self.send("source",id="A",version=1,fact="ASH",span="5")
        self.prep()
        self.perform()
        self.send("source",id="A",version=2,fact="BEECH",span="7")
        self.assertEqual(self.store.context("a","b",6)["next"],"inspect")
        self.send("observe",revision=1,target="dispatch.txt",generation="later",value=None)
        self.assertEqual(self.store.context("a","b",6)["next"],"reconcile")
        for kind in ["delete","revise"]:
            with self.assertRaises(Refused):
                self.send(kind,target="dispatch.txt",desired="BEECH")
        self.send("receipt",revision=1,result="ack")
        self.assertEqual(self.store.context("a","b",7)["next"],"inspect")
        self.send("observe",revision=1,target="dispatch.txt",generation="present",value="ASH")
        self.assertEqual(self.store.context("a","b",8)["next"],"revise_target")

    def test_leave_retired_action_stopped(self):
        self.prep()
        self.perform()
        self.send("observe",revision=1,target="dispatch.txt",generation="user",value="FERN")
        self.send("cancel")
        self.send("receipt",revision=1,result="ack")
        state=self.store.context("a","b",7)
        self.assertEqual(state["next"],"stopped")
        self.assertEqual(state["prior_unverified"]["value"],"FERN")
        self.assertTrue(state["reconciliation_due"])
        with self.assertRaises(Refused):
            self.send("delete")
        with self.assertRaises(Refused):
            self.send("observe",revision=1,target="dispatch.txt",generation="zero",value=None)
        self.send("observe",revision=1,target="dispatch.txt",generation="user",value="FERN")
        self.assertFalse(self.store.context("a","b",7)["reconciliation_due"])

    def test_original_callback_version_required(self):
        self.send("observe",revision=1,target="dispatch.txt",generation="original",value=None)
        original=self.version
        self.send("switch",model="another")
        self.send("observe",revision=1,target="dispatch.txt",generation="new",value=None)
        with self.assertRaises(Refused):
            self.store.change("a","b",original,"approve",5,**self.op,grant="late",expires=20)
        with self.assertRaises(Refused):
            self.send("observe",revision=1,target="dispatch.txt",generation="original",value=None)
        with self.assertRaises(Refused):
            self.send("observe",revision=1,target="dispatch.txt",generation="new",value="surprise")
        self.assertNotIn("original",wire(self.store.context("a","b",4)))

    def test_absent_after_failure_needs_explicit_new_generation(self):
        self.prep()
        self.perform()
        self.send("receipt",revision=1,result="failed")
        self.send("observe",revision=1,target="dispatch.txt",generation="after",value=None)
        self.assertEqual(self.store.context("a","b",5)["next"],"new_revision")
        self.send("revise",target="dispatch.txt",desired="ASH")
        self.send("observe",revision=2,target="dispatch.txt",generation="after",value=None)
        old=self.store.context("a","b",8)
        self.assertEqual(old["prior_effects"][0]["receipt"],"failed")
        self.assertEqual(old["next"],"review")

    def test_held_writer_then_old_version(self):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/"test.db"
            with closing(Journal(db)) as a, closing(Journal(db)) as b:
                version=a.create("owner","task",**MAIN)
                a.db.execute("BEGIN IMMEDIATE")
                b.db.execute("PRAGMA busy_timeout=0")
                with self.assertRaises(sqlite3.OperationalError):
                    b.change("owner","task",version,"cancel",1)
                a.db.rollback()
                a.change("owner","task",version,"switch",1,model="new")
                with self.assertRaises(Refused):
                    b.change("owner","task",version,"cancel",2)

    def test_two_compactions_and_fresh_python_process(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"demo.sqlite"
            with closing(Journal(path))as store:
                ver=store.create("owner","tags",**MAIN)
                for n in range(1,3):
                    ver=store.change("owner","tags",ver,"source",n,id="signed",version=n,
                                     fact=["ASH","BEECH"][n-1],span="p"+str(n))
                    ver=store.change("owner","tags",ver,"compact",n)
                self.assertEqual(store.db.execute("SELECT count(*) FROM events").fetchone(),(1,))
            code="""from contextlib import closing
import json,sys
sys.path.insert(0, sys.argv[1])
from journal import Journal
with closing(Journal(sys.argv[2])) as db:
    print(json.dumps(db.context('owner','tags',3)))"""
            raw=subprocess.check_output([sys.executable,"-I","-B","-S","-c",code,str(HERE),str(path)],timeout=15)
            report=json.loads(raw)
            self.assertEqual(report["next"],"revise_target")
            self.assertEqual(report["checkpoint"],2)
            self.assertEqual(report["sources"]["signed"]["fact"],"BEECH")
            self.assertNotIn("ASH",wire(report))

    def test_event_file(self):
        rows=recorded(HERE/"example.json")
        self.assertEqual(len(rows),22)
        self.assertEqual(rows[14]["outcome"],"stale client")
        self.assertEqual(rows[17]["outcome"],"withhold")
        self.assertEqual(rows[-1]["next"],"stopped")


def positive_controls():
    """Pair each allowed request with exactly one changed fact, using the same initial grant."""
    counts=0
    for rev,owner,worker,mutate in itertools.product([1,2],["client-A","client-B"],
                                                  ["worker-A","worker-B"],["value","generation","target","grant","revision","deadline"]):
        with closing(Journal(":memory:")) as store:
            v=store.create(owner,"job",**{**MAIN,"model":worker})
            if rev==2:
                v=store.change(owner,"job",v,"revise",1,target="dispatch.txt",desired="ASH")
            v=store.change(owner,"job",v,"observe",2,revision=rev,target="dispatch.txt",generation="unchanged",value=None)
            args=dict(revision=rev,target="dispatch.txt",desired="ASH",grant="active")
            v=store.change(owner,"job",v,"approve",3,expires=10,**args)
            args["generation"]="unchanged"
            wrong={**args,**{"value":dict(desired="ash"),"generation":dict(generation="new"),
                             "target":dict(target="elsewhere.txt"),"grant":dict(grant="late"),
                             "revision":dict(revision=rev-1),"deadline":{}}[mutate]}
            with closing(Journal(":memory:")) as alternate:
                store.db.backup(alternate.db)
                try:
                    alternate.change(owner,"job",v,"dispatch",10 if mutate=="deadline" else 4,**wrong)
                except Refused:
                    counts+=1
                else:
                    raise AssertionError("wrong scope or expired")
            store.change(owner,"job",v,"dispatch",4,**args)
    return counts
