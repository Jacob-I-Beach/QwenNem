import json
from pathlib import Path
import sys
from study import HERE,OUT,get,put,sha

def readlines(p):return [json.loads(l) for l in p.read_text(encoding="utf-8-sig").splitlines() if l.strip()]

def prepare(group, paths):
    dst=HERE/"prepared";dst.mkdir(exist_ok=True)
    rows=[];seen=set()
    for tag,path in paths:
        for raw in readlines(path):
            r=dict(raw);r["id"]=tag+"-"+str(r["id"]);r["family"]=tag+"/"+str(r["family"])
            assert r["id"] not in seen;seen.add(r["id"])
            assert r["split"] in ("train","validation") and isinstance(r["target"],str) and r["target"].strip()
            assert r["messages"][-1]["role"] in ("user","tool")
            r["origin_group"]=tag
            if "<think>" in r["target"] or "</think>" in r["target"]:raise ValueError("Unexpected reasoning markup")
            rows.append(r)
    path=dst/(group+".jsonl")
    raw="".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows).encode()
    if path.exists() and path.read_bytes()!=raw:raise RuntimeError("Refusing to replace a frozen input group")
    path.write_bytes(raw)
    counts={s:sum(r["split"]==s for r in rows) for s in ("train","validation")}
    put(dst/(group+"-manifest.json"),{"group":group,"count":counts,"sha256":sha(path),
        "inputs":[{"name":p.name,"label":t,"sha256":sha(p)} for t,p in paths]})
    print(group,counts)
    return path

if __name__=="__main__":
    if sys.argv[1]=="core":
        prepare("core",[("personal",HERE/"teaching/corpus.jsonl"),("public",HERE/"public-replay/replay.jsonl"),
                       ("sciq",HERE/"public-replay/replay-sciq-noncommercial.jsonl")])
    elif sys.argv[1]=="panel":
        prepare("panel",[("panel",Path(sys.argv[2]).resolve())])
