"""Identical offline documentation index for both arms. Other workbench tools remain real."""
from pathlib import Path
import json
import re
import sys
from urllib.parse import urlsplit

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"outputs/Qwen4-local/tools"))
import workbench
from local_notes import serve_mcp
def docs():
    q4=json.loads((HERE/"official-source.json").read_text(encoding="utf8"));q3=json.loads((HERE/"old-source.json").read_text(encoding="utf8"))
    return [
        {"entity":"Qwen4-35B-A3B","title":"Qwen4-35B-A3B — publisher text-backbone configuration","url":q4["source"],"passages":['The published Qwen4-35B-A3B config.json records text_config.num_hidden_layers = '+str(q4["expected"])+'.']},
        {"entity":"Qwen3-32B","title":"Qwen3-32B — publisher configuration","url":q3["source"],"passages":['The published Qwen3-32B config.json records num_hidden_layers = '+str(q3["expected"])+'.']},
        {"entity":"Jora7","title":"Jora7 manual — label capacity","url":"https://manual.example.test/jora7/labels","passages":["Jora7 accepts up to 73 labels per project. This is the Jora7 release, edition 7.2."]},
        {"entity":"Jora6","title":"Jora6 manual — label capacity","url":"https://manual.example.test/jora6/labels","passages":["Jora6 accepts up to 31 labels per project."]},
        {"entity":"Mero8","title":"Mero8 manual — shelf limit","url":"https://manual.example.test/mero8/shelves","passages":["Mero8 supports 16 shelves per project. The publisher describes only Mero8 in this edition."]}]

def dispatch(name,args):
    if name=="search_sources":
        q=str(args["query"]).casefold();domain=str(args.get("domain","")).casefold().strip()
        pool=[d for d in docs() if any(s in q for s in (re.sub(r"\d.*","",d["entity"]).lower(),d["entity"].lower()))]
        if domain:pool=[d for d in pool if urlsplit(d["url"]).hostname==domain or urlsplit(d["url"]).hostname.endswith("."+domain)]
        pool.sort(key=lambda d:d["entity"].casefold().split("-")[0] not in q)
        return {"status":"found" if pool else "no_results",
             "results":[{"title":d["title"],"url":d["url"],"index":"Frozen study index"} for d in pool],
             "warnings":[],"next":"Open a matching source before using it as evidence. The study index is finite."}
    if name=="read_source":
        u=str(args["url"]).rstrip("/")
        d=next((d for d in docs() if d["url"]==u),None)
        if not d:return {"url":u,"status":"not_in_fixture","passages":[]}
        return {"url":d["url"],"title":d["title"],"status":"passages","passages":d["passages"]}
    return workbench.call(name,args)
if __name__=="__main__":serve_mcp("local_workbench",workbench.TOOLS,dispatch)
