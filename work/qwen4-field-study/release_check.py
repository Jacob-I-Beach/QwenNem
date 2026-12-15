"""Verify the delivered files as an offline reader and through the ordinary API."""
import hashlib
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
import archive
import evidence_selector
import field as f
import validate_pages


def check():
    out=f.OUT;w=f.HERE
    assert inspect.getsource(evidence_selector.retrieve)==inspect.getsource(archive.retrieve)
    train=f.jobs("development");transfer=f.jobs("unseen");teacher=[json.loads(l) for l in (out/"teacher-development.jsonl").read_text(encoding="utf8").splitlines()]
    assert set(r["id"] for r in teacher)=={x["id"] for x in train}
    assert not {c["project"] for c in train}&{c["project"] for c in transfer}
    validate_pages.validate(True)
    scratch=Path(tempfile.mkdtemp(prefix="release-check-",dir=w))
    secret=os.environ.get("OPENAI_API_KEY","").encode()
    with zipfile.ZipFile(out/"research-kit.zip") as z:
        assert z.testzip() is None
        assert all(not Path(n).is_absolute() and ".." not in Path(n).parts for n in z.namelist())
        for n in z.namelist():
            if secret and Path(n).suffix in (".py",".html",".json",".jsonl",".txt",".md",".patch"):
                assert secret not in z.read(n),"Credential found in release"
        z.extractall(scratch)
    cmd=[sys.executable,str(scratch/"work/qwen4-field-study/offline_audit.py")]
    replay=subprocess.run(cmd,cwd=scratch,capture_output=True,text=True,check=True)
    print(replay.stdout.strip(),flush=True)
    example=scratch/"example"
    with zipfile.ZipFile(out/"desktop-archive-example.zip") as z:z.extractall(example)
    a=subprocess.run([sys.executable,str(example/"ask_archive.py"),str(example/"example-ledger.txt"),"--mode","records"],
                     cwd=example,capture_output=True,text=True,check=True)
    expected=f.read(out/"daily-demo-check.json")["routes"]["records"]["answer"]
    assert json.loads(a.stdout)==expected
    result=f.read(out/"summary.json");assert result["ordinary_service"]["health"]["status"]=="ok" and set(result["ordinary_service"]["mcp_servers"])=={"local-notes","workspace_checks"}
    health=f.ex.get(f.ex.PUBLIC,"/health");model=f.ex.get(f.ex.PUBLIC,"/v1/models")["data"][0]
    assert health["status"]=="ok" and model["meta"]["n_ctx"]==135168
    with (out/"research-kit.zip").open("rb") as reader:kit_hash=hashlib.file_digest(reader,"sha256").hexdigest()
    f.put(out/"release-check.json",{"utc":f.now(),"split_verified":True,"training_demos":len(teacher),
         "offline_audit":replay.stdout.strip(),"local_example":"Extracted and executed",
         "html":f.read(w/"page-check/validation.json"),"ordinary_desktop_health":health,
         "ordinary_model_context":model["meta"]["n_ctx"],"research_kit_sha256":kit_hash})
    print("Final deployment and release checked",flush=True)


if __name__=="__main__":check()
