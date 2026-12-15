"""Install the proven public checks as on-demand, local MCP tools in this desktop setup."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys

from client import APP,HERE,no_proxy,URL
from fixtures import CODING,RESEARCH,public_case
from properties import probes
from study import LAB,OUT,put_json

def install_file(dst,data):
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():
        if dst.read_bytes()!=data:raise FileExistsError(f"Different existing file: {dst}")
    else:
        with dst.open("xb") as f:f.write(data)

def runtime_files():
    old=HERE.parent/"qwen4-eval";new=APP/"runtime/checks";new.mkdir(parents=True,exist_ok=True)
    install_file(new/"grade_code.py",(old/"grade_code.py").read_bytes())
    source=(HERE/"verification.py").read_text(encoding="utf-8");tree=ast.parse(source)
    pieces=[ast.get_source_segment(source,node) for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in ("norm","calc","public_research")]
    assert len(pieces)==3
    header='"""Public evidence checks from the frozen workflow experiment."""\nimport ast\nimport json\nimport operator\nimport unicodedata\n\n'
    install_file(new/"evidence_checks.py",(header+"\n\n".join(pieces)+"\n").encode())
    for part in ("wasi","deps/wasmtime","deps/wasmtime-51.0.0.dist-info"):
        for src in (old/part).rglob("*"):
            if not src.is_file() or "__pycache__" in src.parts or src.suffix==".pyc":continue
            dst=new/src.relative_to(old);dst.parent.mkdir(parents=True,exist_ok=True)
            if dst.exists():
                if dst.stat().st_size!=src.stat().st_size:raise ValueError(f"Runtime file differs: {dst}")
                continue
            if src.suffix in (".dll",".wasm"):
                try: os.link(src,dst);continue
                except OSError:pass
            shutil.copy2(src,dst)
    license_path=new/"CPython-LICENSE.txt"
    if not license_path.exists():
        import requests
        r=requests.get("https://raw.githubusercontent.com/python/cpython/v3.14.0/LICENSE",timeout=20)
        r.raise_for_status();assert "PYTHON SOFTWARE FOUNDATION" in r.text
        install_file(license_path,r.content)

def examples():
    registry=APP/"checks";workspace=APP/"workspace"
    a=workspace/"occupancy-lab";s=workspace/"studio-source-lab"
    spec=public_case("overlap")
    examples=spec["examples"]+[{"args":r["args"],"want":r["want"]} for r in probes("overlap")]
    install_file(registry/"occupancy-lab.json",(json.dumps({"kind":"python","target":"solution.py","entrypoint":"Solution.occupiedMinutes",
        "preserve_inputs":True,"examples":examples},indent=2)+"\n").encode())
    install_file(a/"solution.py",(LAB/"overlap/outbox/review/solution.py").read_bytes())
    install_file(a/"README.md",("# Occupied minutes\n\n"+spec["contract"]+"\n\nAsk the local assistant to run the registered checks for occupancy-lab. The fixed example was produced by Qwen during the workflow pilot.\n").encode())
    spec=public_case("studio")
    original=LAB/"studio/pristine/sources";names=sorted(p.name for p in original.glob("*.md"))
    for n in names:install_file(s/"sources"/n,(original/n).read_bytes())
    install_file(s/"finding.json",(LAB/"studio/outbox/first/finding.json").read_bytes())
    install_file(s/"README.md",("# Recording-room sources\n\n"+spec["question"]+"\n\nAsk the local assistant to run the registered checks for studio-source-lab. A citation match establishes that the words occur in the file. You must still decide which document governs the session.\n").encode())
    install_file(registry/"studio-source-lab.json",(json.dumps({"kind":"citations","target":"finding.json","fields":spec["fields"],"sources":names},indent=2)+"\n").encode())
    install_file(registry/"README.txt",b"Use a manifest named after a folder in the local workspace. The two supplied manifests show the formats. Python entries support JSON-callable functions and zero-argument classes with a named method. Code runs in a WASI guest with read-only Python standard library access. A cited report is checked against the registered sources. A pass covers the specified checks; source authority and untested cases need independent review.\n")

def add_server(path,entry):
    cfg=json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    servers=cfg.setdefault("mcpServers",{})
    if "workspace_checks" in servers and servers["workspace_checks"]!=entry:raise RuntimeError("A different workspace_checks server is already configured")
    if servers.get("workspace_checks")!=entry:
        servers["workspace_checks"]=entry;put_json(path,cfg)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--register",action="store_true");args=ap.parse_args()
    runtime_files();examples()
    s=importlib.util.spec_from_file_location('deployed_workspace_checks',APP/"tools/workspace_checks.py")
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);tool=m.WorkspaceChecks()
    catalog=tool.call("list_checks",{})
    py=tool.call("check_artifact",{"project":"occupancy-lab"});cit=tool.call("check_artifact",{"project":"studio-source-lab"})
    assert py["result"]["pass"] and py["result"]["total"]==16 and cit["result"]["pass"]
    # A passing sample must not mask a broken verifier. Exercise the original clipping defect
    # in a separate temporary project so the live sample is never replaced.
    import tempfile
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        base=Path(tmp);(base/"checks").mkdir();d=base/"workspace/occupancy-lab";d.mkdir(parents=True)
        shutil.copy2(APP/"checks/occupancy-lab.json",base/"checks/occupancy-lab.json")
        shutil.copy2(LAB/"overlap/outbox/first/solution.py",d/"solution.py")
        broken=m.WorkspaceChecks(base).call("check_artifact",{"project":"occupancy-lab"})
        assert not broken["result"]["pass"]
    proof={"catalog":catalog,"fixed_code":py,"faulty_code":broken,"cited_report":cit}
    if args.register:
        entry={"command":sys.executable,"args":["-I","-B",str(APP/"tools/workspace_checks.py")]}
        add_server(APP/"state/mcp.json",entry);add_server(APP/"state/qwen-code-profile/settings.json",entry)
        with no_proxy() as session:
            info=session.post(URL+"/api/mcp/reload",json={},timeout=20);info.raise_for_status()
            servers={d["name"]:d for d in info.json()["servers"]}
            assert servers["workspace_checks"]["error"] is None and "local-notes" in servers
            received={}
            for name,expected in (("occupancy-lab",py),("studio-source-lab",cit)):
                resp=session.post(URL+"/api/mcp/call",json={"server":"workspace_checks","tool":"check_artifact","arguments":{"project":name}},timeout=30)
                resp.raise_for_status();v=resp.json();actual=json.loads(v["content"])
                assert not v["is_error"] and actual==expected
                received[name]=actual
            proof["web_mcp"]=received
    put_json(OUT/"deployed-checks.json",proof)
    print("Registered" if args.register else "Prepared",py["result"]["total"],"coding checks; original defect rejected; research receipt validated.",flush=True)

if __name__=="__main__":main()
