"""Assemble the isolated candidate from the existing local profile without activating it."""
from hashlib import sha256
import importlib.metadata
import json
from pathlib import Path
import shutil
import sys
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=HERE.parent/"Qwen4-local/state/qwen-desktop-profile"
PROFILE=HERE/"profile"

def put(path,value):
    tmp=path.with_suffix(".part");tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf8");tmp.replace(path)

def support():
    extra=ROOT/"work/qwen4-paired-projects/deps";sys.path.insert(0,str(extra))
    versions={};tmp=HERE/"support.part"
    with zipfile.ZipFile(tmp,"w",compression=zipfile.ZIP_DEFLATED) as bundle:
        for package,top in (("openpyxl","openpyxl"),("et-xmlfile","et_xmlfile"),("tzdata","tzdata"),("pypdf","pypdf")):
            dist=importlib.metadata.distribution(package);versions[package]=dist.version
            for entry in dist.files or []:
                parts=entry.parts
                if not parts or any(v in ("..","__pycache__") for v in parts) or entry.suffix==".pyc":continue
                if parts[0]==top or parts[0].endswith(".dist-info") and ("license" in str(entry).lower() or entry.name=="METADATA"):
                    p=Path(dist.locate_file(entry))
                    if p.is_file():bundle.write(p,entry.as_posix())
    tmp.replace(HERE/"support.zip")
    return versions

def build():
    versions=support()
    sys.path.insert(0,str(HERE));from desk import DEFS
    PROFILE.mkdir(exist_ok=True);notebook=PROFILE/"notebook";notebook.mkdir(exist_ok=True)
    cfg=json.loads((BASE/"settings.json").read_text(encoding="utf-8-sig"))
    # Both existing local aliases are preserved. Stage only known local connections.
    allowed={"workspace_checks","local-notes","local_images","local_workbench"}
    cfg["mcpServers"]={k:v for k,v in cfg["mcpServers"].items() if k in allowed}
    cfg["modelProviders"]={"openai":[v for v in cfg["modelProviders"]["openai"] if v.get("baseUrl","").startswith("http://127.0.0.1:")]}
    assert any(v["id"]==cfg["model"]["name"] for v in cfg["modelProviders"]["openai"])
    bench=cfg["mcpServers"]["local_workbench"];bench.setdefault("env",{})["QWEN_HOME"]=str(PROFILE)
    notes=cfg["mcpServers"]["local-notes"];notes["args"][notes["args"].index("--directory")+1]=str(notebook)
    python=bench["command"]
    cfg["mcpServers"]["local_desk"]={"command":python,"args":["-I","-B",str(HERE/"desk.py")],
                  "cwd":str(HERE),"env":{"QWEN_HOME":str(PROFILE)},"alwaysLoadTools":False,"timeout":30000}
    cfg.setdefault("tools",{}).setdefault("toolSearch",{}).update(enabled=True,threshold=0)
    allowed_tools=cfg.setdefault("permissions",{}).setdefault("allow",[])
    for _,s,_ in DEFS:
        key="mcp__local_desk__"+s["name"]
        if key not in allowed_tools:allowed_tools.append(key)
    hook=lambda args:{"type":"command","command":python,"args":["-I","-B",*args],"timeout":5}
    cfg["hooks"]["PreToolUse"].append({"matcher":"^(?:mcp__local_desk__.*|tool_call)$","hooks":[hook([str(HERE/"desk.py"),"--bind"])]})
    cfg["hooks"]["UserPromptSubmit"].append({"hooks":[hook([str(HERE/"intent_hint.py")])]})
    put(PROFILE/"settings.json",cfg)
    prompt=(BASE/"QWEN.md").read_text(encoding="utf8").rstrip()+"\n\n"+(HERE/"prompt-addition.md").read_text(encoding="utf8").strip()+"\n"
    (PROFILE/"QWEN.md").write_text(prompt,encoding="utf8")
    for skill in ("source-check","scoped-file-work"):
        dest=PROFILE/"skills"/skill;dest.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(BASE/"skills"/skill/"SKILL.md",dest/"SKILL.md")
    put(HERE/"tool-list.json",[{"group":g,"name":s["name"],"description":s["description"],"workspace_file_tool":bool(paths)} for g,s,paths in DEFS])
    put(HERE/"candidate-manifest.json",{"state":"staged","added_tools":len(DEFS),"support_versions":versions,
        "base_prompt_sha256":sha256((BASE/"QWEN.md").read_bytes()).hexdigest(),
        "base_settings_sha256":sha256((BASE/"settings.json").read_bytes()).hexdigest(),
        "candidate_prompt_sha256":sha256((PROFILE/"QWEN.md").read_bytes()).hexdigest(),
        "candidate_settings_sha256":sha256((PROFILE/"settings.json").read_bytes()).hexdigest(),
        "support_zip_sha256":sha256((HERE/"support.zip").read_bytes()).hexdigest(),
        "implementation_sha256":{n:sha256((HERE/n).read_bytes()).hexdigest() for n in ("desk.py","desk_files.py","desk_tables.py","desk_compare.py","desk_quantities.py","intent_hint.py","prompt-addition.md")},
        "tool_loading":"native deferred discovery with zero speculative preload budget; existing explicitly eager tools preserved"})
    print("Staged",len(DEFS),"new tools in",PROFILE.name)
if __name__=="__main__":build()
