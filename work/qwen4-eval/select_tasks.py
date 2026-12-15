"""Freeze the sample by stable task IDs before reading any model's result."""
from pathlib import Path
import base64
import collections
import hashlib
import io
import json
import pickle
import re
import sys
import zlib

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(0, str(HERE / "deps"))
import duckdb

SEED = "4060-local-evaluation-1208-v1"
GPT4O = "gpt-4o-2024-08-06"

def key(value):
    return hashlib.sha256((SEED + "|" + value).encode()).hexdigest()

def rows(name):
    rel = duckdb.read_parquet(str(DATA / (name + ".parquet")))
    return [dict(zip(rel.columns, row)) for row in rel.fetchall()]

class DataOnly(pickle.Unpickler):
    def find_class(self, module, name):
        raise ValueError("Object construction is disabled")
    def persistent_load(self, pid):
        raise ValueError("External objects are disabled")

def private_cases(s):
    if s.lstrip().startswith("["):
        return json.loads(s)
    raw = zlib.decompressobj().decompress(base64.b64decode(s), 120 * 1024**2)
    data = DataOnly(io.BytesIO(raw)).load()
    return json.loads(data) if isinstance(data, (str, bytes)) else data

def main():
    db=duckdb.connect()
    db.read_parquet(str(DATA/"live-answer.parquet")).create_view("archives")
    refs = {q for (q,) in db.execute("select question_id from archives where model_id=?",[GPT4O]).fetchall()}
    out=[]
    for task in ("web_of_lies_v2","spatial","zebra_puzzle"):
        candidates=[r for r in rows("live-reason") if r["task"]==task and r["question_id"] in refs and len(r["turns"])==1]
        for r in sorted(candidates,key=lambda r:key(r["question_id"]))[:4]:
            out.append({"id":r["question_id"],"suite":"logic","stratum":task,"prompt":r["turns"][0],"expected":r["ground_truth"]})
    eligible=collections.defaultdict(list)
    coding=db.read_parquet(str(DATA/"live-coding.parquet"))
    coding.create_view("coding_questions")
    info=coding.project("question_id,task,turns,original_json,public_test_cases")
    for rr in info.fetchall():
        r=dict(zip(info.columns,rr))
        o=r.get("original_json") or {}
        if r["question_id"] not in refs or r["task"]!="LCB_generation" or o.get("platform")!="leetcode" or not re.search(r"->\s*(int|bool)\s*:",o.get("starter_code") or ""):
            continue
        public=json.loads(r["public_test_cases"])
        if not public or not all(x["testtype"]=="functional" and type(json.loads(x["output"])) in (int,bool) for x in public):
            continue
        eligible[o["difficulty"]].append(r)
    for level in ("easy","medium","hard"):
        for r in sorted(eligible[level],key=lambda r:key(r["question_id"]))[:4]:
            o=r["original_json"]
            public=json.loads(r["public_test_cases"])
            packed=db.execute("select private_test_cases from coding_questions where question_id=?",[r["question_id"]]).fetchone()[0]
            private=[x for x in private_cases(packed) if len(x["input"].encode())<=32768 and x["testtype"]=="functional"]
            distinct={x["input"]:x for x in private if x["input"] not in {t["input"] for t in public}}
            by_hash=sorted(distinct.values(),key=lambda x:key(x["input"]))
            selected=by_hash[:16]
            for x in sorted(distinct.values(),key=lambda x:-len(x["input"]))[:2]:
                if x not in selected:selected.append(x)
            cases=[]
            for name,items in (("public",public),("heldout",selected)):
                for x in items:
                    args=[json.loads(k) for k in x["input"].strip().splitlines() if k.strip()]
                    cases.append({"kind":name,"args":args,"want":json.loads(x["output"])})
            if not selected:raise ValueError("No hidden examples for "+r["question_id"])
            out.append({"id":r["question_id"],"suite":"code","stratum":level,"title":o["question_title"],"prompt":r["turns"][0],"function":json.loads(o["metadata"])["func_name"],"cases":cases})
    aimes=json.loads(rows("gpt41-aime")[0]["model_outputs"])["examples"]
    for band,lo in (("1–5",1),("6–10",6),("11–15",11)):
        group=[r for r in aimes if lo<=int(r["id"].split("-")[-1])<lo+5]
        for row in sorted(group,key=lambda r:key("AIME25:"+r["id"]))[:3]:
            out.append({"id":"AIME25:"+row["id"],"suite":"math","stratum":band,"prompt":row["problem"]+"\nGive your final integer in \\boxed{}.","expected":str(row["answer"])})
    assert collections.Counter(x["suite"] for x in out)=={"code":12,"logic":12,"math":9}
    # Read archived outputs only after membership is fixed.
    ref={}
    for item in out:
        if item["suite"]=="math":
            row=next(r for r in aimes if "AIME25:"+r["id"]==item["id"])
            ref[item["id"]]={"model":"gpt-4.1-2025-04-14","first_final":row["model_answers"][0],"all_finals":row["model_answers"]}
        else:
            response=db.execute("select choices from archives where model_id=? and question_id=?",[GPT4O,item["id"]]).fetchone()[0]
            ref[item["id"]]={"model":GPT4O,"answer":response[0]["turns"][0]}
    (DATA/"tasks.json").write_text(json.dumps(out,ensure_ascii=False),encoding="utf-8")
    (DATA/"reference.json").write_text(json.dumps(ref,ensure_ascii=False),encoding="utf-8")
    for group,source in (("code","live-grades"),("logic","archive-grades-5896e3b1")):
        grades={}
        for r in out:
            if r["suite"]==group:
                value=db.execute("select score from read_parquet(?) where question_id=? and model=?",[str(DATA/(source+".parquet")),r["id"],GPT4O]).fetchone()
                if value:grades[r["id"]]=value[0]
        if group=="logic":grades={"revision":"5896e3b11081702c7f93f4733605fa4f5a072a11","grades":grades}
        (DATA/f"official-gpt4o-{group}-grades.json").write_text(json.dumps(grades,indent=2),encoding="utf-8")
    print([(x["suite"],x["stratum"],x.get("title",x["id"][:13])) for x in out])
    print("Code cases",sum(len(x["cases"]) for x in out if x["suite"]=="code"))

if __name__=="__main__":main()
