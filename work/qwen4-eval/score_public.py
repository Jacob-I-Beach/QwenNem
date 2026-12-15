from pathlib import Path
import json
import re
import sys

from grade_code import Grader, codeblock

HERE=Path(__file__).resolve().parent
DATA=HERE/"data"
WORDS=dict(zip("zero one two three four five six seven eight nine ten".split(),map(str,range(11))))

def norm(s):
    s=s.casefold().replace("\\text","").replace("\\mathrm","").replace("\\mathbf","")
    s=s.replace("{","").replace("}","").replace("$","").replace("*","").strip().strip(".!;: ")
    s=re.sub(r"^(?:an? |the )","",s)
    return WORDS.get(s,s)

def extract(item,answer):
    solution=re.findall(r"<solution>(.*?)</solution>",answer,re.S|re.I)
    boxed=re.findall(r"\\boxed\{(?:\\(?:text|mathrm|mathbf)\{)?([^{}]*?)\}(?:\})?",answer)
    bold=re.findall(r"\*\*([^*]+)\*\*",answer)
    last=next((l.strip() for l in reversed(answer.splitlines()) if l.strip()),"")
    if item["suite"]=="math":
        for s in [*reversed(boxed),*reversed(bold),last]:
            m=re.search(r"(?<![\d.-])(\d{1,3})(?!\d|\.\d)(?:[.\s$!}]*)$",s.strip())
            if m:return str(int(m[1]))
        return None
    if item["stratum"]=="web_of_lies_v2":
        a=re.findall(r"\b(yes|no|unknown)\b(?:\*\*)?\s*[,;]\s*(?:\*\*)?(yes|no|unknown)\b(?:\*\*)?\s*[,;]\s*(?:\*\*)?(yes|no|unknown)\b",answer,re.I)
        return ", ".join(v.lower() for v in a[-1]) if a else None
    for s in [*reversed(solution),*reversed(boxed),*reversed(bold),last]:
        if not s.strip():continue
        v=norm(s)
        if v in ("answer","final answer","solution","therefore"):continue
        if v.startswith("answer:"):v=norm(v.split(":",1)[1])
        if len(v)<100:return v
    return None

def correct(item,p):
    g=norm(item["expected"])
    if p is None:return False
    if p==g:return True
    # These aliases are declared symmetrically before scoring either model.
    aliases={"tetrahedron":{"triangular pyramid","regular tetrahedron"},"square pyramid":{"square-based pyramid","square based pyramid"},"satire movies":{"satire","satire movie","satirical movies"}}
    return p in aliases.get(g,set())

def grade():
    sys.path.insert(0,str(HERE/"deps"));import duckdb
    tasks=json.loads((DATA/"tasks.json").read_text(encoding="utf-8"))
    refs=json.loads((DATA/"reference.json").read_text(encoding="utf-8"))
    math_ref={}
    if (DATA/"gpt4o-aime.parquet").exists():
        raw=duckdb.sql("select model_outputs from read_parquet(?)",params=[str(DATA/"gpt4o-aime.parquet")]).fetchall()[0][0]
        math_ref={"AIME25:"+e["id"]:e for e in json.loads(raw)["examples"]}
    local_path=DATA/"local-public.jsonl"
    local=[json.loads(l) for l in local_path.read_text(encoding="utf-8").splitlines()] if local_path.exists() else []
    by={(x["id"],x["thinking"]):x for x in local}
    g=Grader();out=[]
    for item in tasks:
        ref=refs[item["id"]]
        row={"id":item["id"],"suite":item["suite"],"stratum":item["stratum"],"title":item.get("title",item["id"][:12]),"scores":{}}
        if item["suite"]=="math":
            row["scores"]["gpt41_first"]={"pass":str(ref["first_final"]).strip()==item["expected"],"parsed":str(ref["first_final"])}
            row["gpt41_repeated"]=[str(a).strip()==item["expected"] for a in ref["all_finals"]]
            if item["id"] in math_ref:
                e=math_ref[item["id"]]
                assert item["prompt"].startswith(e["problem"]) and str(e["answer"])==item["expected"]
                row["scores"]["gpt4o_math_first"]={"pass":str(e["model_answers"][0]).strip()==item["expected"],"parsed":str(e["model_answers"][0])}
                row["gpt4o_math_repeated"]=[str(a).strip()==item["expected"] for a in e["model_answers"]]
        def go(answer):
            if item["suite"]=="code":return g.check(codeblock(answer),item["function"],item["cases"])
            p=extract(item,answer);return {"pass":correct(item,p),"parsed":p,"expected":item["expected"]}
        if "answer" in ref:row["scores"]["gpt4o_aug"]=go(ref["answer"])
        for on in [False,True]:
            rec=by.get((item["id"],on))
            if rec:
                grade=go(rec["answer"])
                grade.update({k:rec.get(k) for k in ["wall_s","first_answer_s","reasoning_characters","finish"]})
                grade["tokens"]=rec["usage"].get("completion_tokens")
                row["scores"]["qwen_on" if on else "qwen_off"]=grade
        out.append(row)
    dest=DATA/"scored.json";tmp=dest.with_suffix(".tmp");tmp.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8");tmp.replace(dest)
    for suite in ("code","logic","math"):
        rr=[r for r in out if r["suite"]==suite]
        for label in ["qwen_off","qwen_on","gpt4o_aug","gpt4o_math_first","gpt41_first"]:
            vs=[r["scores"][label]["pass"] for r in rr if label in r["scores"]]
            if vs:print(suite,label,sum(vs),len(vs))

if __name__=="__main__":grade()
