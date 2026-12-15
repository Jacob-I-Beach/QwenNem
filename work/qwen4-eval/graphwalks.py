"""A supplementary public long-context spot check using the original release."""
from collections import defaultdict
import gzip
import hashlib
import json
import re
import sys

from run_public import DATA,HERE,call
from run_long import tok
sys.path.insert(0,str(HERE/"deps"))
import duckdb

def verify(prompt,typ,gold):
    graph=defaultdict(set);parents=defaultdict(set)
    for a,b in re.findall(r"^([0-9a-f]{10}) -> ([0-9a-f]{10})\s*$",prompt,re.M):
        graph[a].add(b);parents[b].add(a)
    operation=prompt.rsplit("Operation:",1)[1]
    if typ=="parents":
        target=re.search(r"parents of node ([0-9a-f]{10})",operation)[1]
        return parents[target]-{target}==gold
    m=re.search(r"BFS from node ([0-9a-f]{10}) with depth (\d+)",operation)
    start,depth=m[1],int(m[2])
    seen={start};front={start};walk={start}
    for _ in range(depth):
        front={v for u in front for v in graph[u]}-seen;seen.update(front)
        walk={v for u in walk for v in graph[u]}
    # The 2025 wording could also be read as counting walks with revisits.
    return front==gold and walk==gold

def select():
    db=duckdb.connect();db.execute("set threads=1")
    records=[]
    for typ in ("bfs","parents"):
        cur=db.execute("select prompt,answer_nodes from read_parquet(?) where problem_type=? and prompt_chars>90000 order by sha256('the user-4060-graph-1|'||prompt)",[str(DATA/"graphwalks-2025.parquet"),typ])
        candidate=None
        while (batch:=cur.fetchmany(3)) and candidate is None:
            for prompt,nodes in batch:
                n=len(tok.encode_ordinary(prompt))
                if not (85000<=n<=130800) or not nodes:continue
                if not verify(prompt,typ,set(nodes)):continue
                candidate={"type":typ,"tokens_before_template":n,"sha256":hashlib.sha256(prompt.encode()).hexdigest(),"expected":sorted(nodes),"prompt":prompt}
                break
        if candidate is None:
            print("No unambiguous eligible item",typ);continue
        records.append(candidate);print(typ,candidate["tokens_before_template"],len(candidate["expected"]),candidate["sha256"])
    with gzip.open(DATA/"graph-selected.json.gz","wt",encoding="utf-8") as f:json.dump(records,f)
    return records

def main():
    src=DATA/"graph-selected.json.gz"
    if not src.exists():select()
    with gzip.open(src,"rt",encoding="utf-8") as f:items=json.load(f)
    out=DATA/"graph-results.jsonl"
    done={(r["type"],r["thinking"]) for r in (json.loads(l) for l in out.read_text(encoding="utf-8").splitlines())} if out.exists() else set()
    for i,item in enumerate(items):
        for on in ((False,True) if i==0 else (True,False)):
            if (item["type"],on) in done:continue
            rec=call([{"role":"user","content":item["prompt"]}],on,cap=3584,budget=1800)
            last=rec["answer"].strip().splitlines()[-1] if rec["answer"].strip() else ""
            m=re.search(r"Final Answer:\s*\[([^\]]*)\]",last,re.I)
            got={x.strip().strip("'\"") for x in m[1].split(",") if x.strip()} if m else set()
            gold=set(item["expected"]);hit=len(got&gold)
            rec.update(type=item["type"],thinking=on,sha256=item["sha256"],parsed_nodes=sorted(got),gold_nodes=sorted(gold),
                       exact=got==gold and bool(m),f1=2*hit/(len(got)+len(gold)),formatted=bool(m))
            with out.open("a",encoding="utf-8") as f:f.write(json.dumps(rec,ensure_ascii=False)+"\n")
            print(item["type"],on,rec["usage"]["prompt_tokens"],rec["f1"],flush=True)

if __name__=="__main__":
    if "--select" in sys.argv:select()
    else:main()
