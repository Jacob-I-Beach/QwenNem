"""Wire the workbench into both local native profiles, preserving unrelated settings."""
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
OUTPUTS = HERE.parents[1]/"outputs"
APP = OUTPUTS/"Qwen4-local"
TOOLS = APP/"tools"
MAIN = APP/"state/qwen-desktop-profile"
R1 = OUTPUTS/"Qwen4-weight-transfer/desktop-profile"

for profile in (MAIN, R1):
    path = profile/"settings.json"
    cfg = json.loads(path.read_text(encoding="utf-8-sig"))
    python = cfg["mcpServers"]["workspace_checks"]["command"]
    local = "local_workbench"
    args = ["-I", "-B", str(TOOLS/"workbench.py")]
    cfg["mcpServers"][local] = {"command":python,"args":args,"cwd":str(TOOLS),
        "env":{"QWEN_HOME":str(profile)},"alwaysLoadTools":True,"timeout":30000}
    for server in cfg["mcpServers"].values():
        server["cwd"] = str(Path(server["args"][2]).parent)
    names = ["search_sources","read_source","workspace_inventory","verify_text_file","compute_check"]
    allowed = cfg["permissions"]["allow"]
    for name in names:
        permission = f"mcp__{local}__{name}"
        if permission not in allowed: allowed.append(permission)
    h = {"type":"command","command":python,"args":[*args,"--hook"],"timeout":5}
    for kind,matcher in (("PreToolUse","^mcp__local_workbench__(?:workspace_inventory|verify_text_file)$"),
                         ("PostToolUse","^mcp__local_workbench__verify_text_file$"),("UserPromptSubmit",None)):
        groups = cfg["hooks"].setdefault(kind,[])
        if not any(h in g["hooks"] for g in groups):
            groups.append({"hooks":[h],**({"matcher":matcher} if matcher else {})})
    tmp = path.with_suffix(".json.edit")
    tmp.write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    tmp.replace(path)
    if profile != MAIN:
        shutil.copyfile(MAIN/"QWEN.md",profile/"QWEN.md")
        for name in ("source-check","scoped-file-work"):
            dest=profile/"skills"/name
            dest.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(MAIN/"skills"/name/"SKILL.md",dest/"SKILL.md")
