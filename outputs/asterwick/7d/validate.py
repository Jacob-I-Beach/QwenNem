"""Run the public Phase 7D kit sequentially. No models, machine probes or downloads."""
import html.parser
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import report
import test_journal


class Viewer(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.targets=[]
        self.links=[]

    def handle_starttag(self,tag,attrs):
        props=dict(attrs)
        if "id" in props:
            key=props["id"]
            assert key not in self.ids
            self.ids.add(key)
        if "data-open" in props:
            self.targets.append(props["data-open"])
        if "href" in props:
            self.links.append(props["href"])
        assert "src" not in props and tag not in ("form","iframe","embed","object")


def check():
    body=(HERE/"index.html").read_text("utf-8")
    assert "default-src 'none'" in body
    dom=Viewer()
    dom.feed(body)
    assert len(dom.targets)==4 and all(t in dom.ids for t in dom.targets)
    for link in dom.links:
        assert (HERE/link).resolve().is_relative_to(HERE.parents[2])
        assert (HERE/link).is_file(),link
    data,=re.findall(r'<script type="application/json" id="data">([^<]+)</script>',body)
    assert data==report.packed(),"viewer and current replay disagree"
    d=json.loads(data)
    assert d["matrix"]=={"accepted":2,"refused":430,"transitions":432}
    assert d["equal_controls"]==48
    assert d["preserved"]==dict(cases=120,actual_writes=22,actual_blocked=25,after_inspection=13,
                                  eligible=22,withhold=25,no_create=73,false_allow=0,
                                  lost_valid=0,outcome_changed=0)
    assert d["first"]["lost_valid"]==6 and d["first"]["eligible"]==16
    assert d["outcomes"]=={"file_only":118,"strict":63,"allow_precheck":69,
                           "verified_creates":22,"blocked":25}
    assert d["policies"]==[92,156,40] and d["sample"]==0
    assert d["cost"]==dict(eager_ADA=[59,40,19],gated_ADA=[44,27,17],
                            eager_BDB=[45,22,23],gated_BDB=[51,22,29])
    assert len(d["replay"])==22 and d["transfer"]["v2"]==18
    assert d["readback"]["revised"]=="70" and d["readback"]["compactions"]==2
    assert d["lessons"]["successful_fixture_replays"]==60
    print("Replayed the project, grader summaries, decisions, clock and teaching controls.")


def main():
    if not __debug__ or sys.version_info<(3,11):
        raise RuntimeError("Use Python 3.11+ without optimization")
    failures=[]
    out=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test_journal))
    if not out.wasSuccessful():
        failures.append("journal")
    for group in ("evidence","learning","research","teaching","assessment","product"):
        folder=HERE/group
        print(group,flush=True)
        run=subprocess.run([sys.executable,"-I","-B","-S","-X","utf8",str(folder/"validate.py")],
                           cwd=folder,timeout=45)
        if run.returncode:
            failures.append(group)
    check()
    if failures:
        raise RuntimeError("7D checks failed — "+", ".join(failures))
    print("7D offline checks passed. No live model or user votes.")


if __name__=="__main__":
    main()
