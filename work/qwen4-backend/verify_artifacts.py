"""Replay the graders, confirm restored service and validate the published research files."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
import json
import zipfile
import hashlib
from compare_weights import make_task,extract,Checks,public_case
from experiment import OUT,HERE,APP,PUBLIC,read,get,sha
from packets import grade
from semantic_score import semantic_grade
from publish_study import summarize_weights,summarize_memory

class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.files=[];self.tables=0
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=="table":self.tables+=1
        if tag in ("a","img"):
            url=d.get("href") or d.get("src")
            if url:self.files.append(url)

def verify():
    w=read(OUT/"weight-audit.json");assert w["reconstruction_matches"]
    assert w["reconstructed_stock_sha256"]==w["official_first_shard_sha256"]
    assert w["first_shard_tensors"]+w["second_shard_tensors"]==912 and all(v["changed_bytes"]>0 for v in w["tensor_regions"].values())
    assert len(w["tensor_regions"])==78 and w["header_changed_bytes"]==0
    for f,digest in zip(sorted((APP/"models").glob("*UD-IQ4_XS*.gguf")),[w["first_shard_local_sha256"],w["shared_second_shard_sha256"]],strict=True):
        with f.open("rb") as inp:assert hashlib.file_digest(inp,"sha256").hexdigest()==digest
    summary=read(OUT/"summary.json");backend=read(OUT/"backend-results.json");assert len(backend["runs"])==6
    assert summary["memory"]==summarize_memory(backend)
    repeat=read(OUT/"memory-repeat-results.json")
    assert len(repeat["runs"])==2
    key=read(HERE/"packets"/f"{repeat['seed']}-key.json")
    for arm in repeat["runs"]:
        sample=next(x for x in arm["samples"] if x["workload"]=="long")
        assert semantic_grade(sample["answer"],key)==arm["long_semantic"]
        assert arm["actual_slots"]==arm["expected_slots"] and arm["same_final_bytes"]
    for run in backend["runs"]:
        key=read(HERE/"packets"/f"{run['seed']}-key.json")
        assert run["within_tolerance"]
        for v in run["samples"]:
            assert v["timings"]["cache_n"]==0
            if v["workload"] in ("short","long"):assert grade(v["answer"],key)==v["grade"]
            if v["workload"]=="long":assert v["usage"]["prompt_tokens"]==131072
    direct=read(OUT/"stock-comparison-results.json");protocol=read(OUT/"stock-comparison-protocol.json");g=Checks()
    for q in direct["runs"]:
        prompt,docs=make_task(q["task"]);assert sha(prompt.encode())==protocol["task_sha256"][q["task"]]
        raw=extract(q["task"],q["answer"]);assert sha(raw)==q["artifact_sha256"]
        repeat=g.hidden(q["task"],public_case(q["task"]),docs,raw)
        assert (repeat["pass"],repeat["correct"],repeat["total"])==(q["grade"]["pass"],q["grade"]["correct"],q["grade"]["total"])
    assert summarize_weights(direct)==summary["capability"]
    ctrl=read(OUT/"native-loader-controls.json")
    assert ctrl["controls"]["rejected_shape"] and ctrl["controls"]["rejected_bounds"] and ctrl["controls"]["same_canary"]
    for p,wanted in [(OUT/"runtime/rustingstrata-research.exe",ctrl["executable_sha256"]),
                     (APP/"runtime/rustingstrata.exe",ctrl["original_executable_sha256"])]:
        with p.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==wanted
    assert not (HERE/"stock-view/temporary-ranges/official-ranges.bin").exists()
    p=Page();p.feed((OUT/"report.html").read_text(encoding="utf8"))
    for link in p.files:
        parsed=urlsplit(link)
        if not parsed.scheme:assert (OUT/unquote(parsed.path)).exists(),link
    with zipfile.ZipFile(OUT/"research-kit.zip") as z:
        assert z.testzip() is None and "native-runtime/LICENSE.md" in z.namelist()
        compile(z.read("work/qwen4-backend/compare_weights.py"),"<public shared task helpers>","exec")
    assert (OUT/"memory-and-latency.png").read_bytes().startswith(b"\x89PNG")
    assert get(PUBLIC,"/health")["status"]=="ok"
    assert get(PUBLIC,"/v1/models")["data"][0]["meta"]["n_ctx"]==135168
    assert {v["name"] for v in get(PUBLIC,"/api/mcp")["servers"]}.issuperset({"local-notes","workspace_checks"})
    print(f"Verified 912-tensor identity, {len(backend['runs'])} cold profiles, all 32 independently regraded completions, {p.tables} tables, report links, PNG, archive and the restored local service.")
if __name__=="__main__":verify()
