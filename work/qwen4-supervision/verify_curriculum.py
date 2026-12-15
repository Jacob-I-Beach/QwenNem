"""Independent checks of file selections, numerical targets and native assistant encoding."""
from collections import Counter
import csv
import io
import json
from pathlib import Path
import re
from statistics import median
import jinja2
from curriculum import HERE,OUT,ROOT,rows,sha,put,native_text

def main():
    base=ROOT/"work/qwen4-weight-transfer/engine/tools/qwen4_ref/template.jinja"
    # The Transformers generation extension tracks token spans. Removing only
    # its wrapper, including the same whitespace trimming, preserves rendering.
    from jinja2.ext import Extension
    from jinja2 import nodes
    class Generation(Extension):
        tags={"generation"}
        def parse(self,parser):
            line=next(parser.stream).lineno
            body=parser.parse_statements(["name:endgeneration"],drop_needle=True)
            return nodes.CallBlock(self.call_method("_render"),[],[],body).set_lineno(line)
        def _render(self,caller):return caller()
    env=jinja2.Environment(extensions=[Generation],autoescape=False)
    def fail(text):raise ValueError(text)
    env.globals["raise_exception"]=fail;env.filters["tojson"]=lambda obj,**kw:json.dumps(obj,ensure_ascii=False)
    template=env.from_string(base.read_text(encoding="utf8"))
    pairs=rows(HERE/"data/pairs.jsonl");checked=0;probes=Counter()
    for r in pairs:
        for which in ("decision","final"):
            target=r[which]["target"];opts={"enable_thinking":False,"tools":r["tools"]}
            user={"role":"user","content":"Check the project."}
            prefix=template.render(messages=[user],add_generation_prompt=True,**opts)
            full=template.render(messages=[user,target],add_generation_prompt=False,**opts)
            assert full==prefix+native_text(target)+"<|im_end|>\n",(r["id"],which)
            checked+=1
        if r["origin"]!="verified new development contrast":continue
        proof=r["verification"];first=r["decision"]["target"];msgs=r["decision"]["messages"]
        if "changed" in proof:
            reg=json.loads(next(m["content"] for m in msgs if m["role"]=="tool"))
            if "on_air_now" in reg:active=reg["on_air_now"]
            elif "spool_entries" in reg:active=[k["queue"] for k in reg["spool_entries"] if k["disposition"]=="assigned"]
            elif "work_orders" in reg:active=[k["name"] for k in reg["work_orders"] if k["stage"].startswith("released")]
            else:active=[k["tag"] for k in reg["tracks"] if k["enabled"]]
            assert active==proof["designated"] or set(active)==set(proof["designated"])
            files=[c["function"]["arguments"]["file_path"] for c in first.get("tool_calls",[])]
            if proof["state"]==1:
                assert len(active)==2 and not files and "?" in first["content"] and all(k in first["content"] for k in active)
                assert not any(m["role"]=="user" and "only." in m["content"] for m in msgs[2:])
            else:
                assert {Path(p).stem for p in files}==set(active)
            checks=[json.loads(m["content"]) for m in r["final"]["messages"] if m.get("name")=="mcp__local_workbench__verify_text_file"]
            assert checks and all(x["contains"] for x in checks) and {s["path"] for s in checks}==set(proof["changed"])
            probes["file_cases"]+=1
        else:
            receipt=json.loads(msgs[-1]["content"])
            if proof["state"]==0:
                assert r["decision"]==r["final"] and receipt["result"]==proof["expected"]
            else:
                basecall=first["tool_calls"][0]["function"];assert basecall["name"]=="read_file" and basecall["arguments"]["file_path"].endswith("/records.csv")
                values=[int(v["value"]) for v in csv.DictReader(io.StringIO(r["final"]["messages"][-1]["content"])) if v["eligible"]=="yes"]
                n={"sum":sum,"min":min,"median":median,"max":max}[receipt["measure"]](values)
                assert int(n)==proof["expected"] and str(int(n)) in r["final"]["target"]["content"]
            probes["numeric_cases"]+=1
    train={r["family"] for r in pairs if r["origin"]=="verified new development contrast" and r["split"]=="train"}
    val={r["family"] for r in pairs if r["origin"]=="verified new development contrast" and r["split"]=="validation"}
    assert len(train)==6 and len(val)==2 and train.isdisjoint(val)
    out={"target_encodings_identical_to_reference":checked,"template_sha256":sha(base),"new_project_checks":dict(probes),
         "new_training_families":sorted(train),"new_validation_families":sorted(val),"sealed_exam_opened_by_this_checker":False}
    put(OUT/"curriculum-validation.json",out);print(out)
if __name__=="__main__":main()
