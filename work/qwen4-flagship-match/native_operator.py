"""A simulated user available only in a disposable native project."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"outputs/Qwen4-local/tools"))
from local_notes import serve_mcp,schema
def main():
    cfg=json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
    def call(name,args):
        if name!="ask_operator":raise ValueError("Unknown project operation.")
        q=str(args.get("question","")).lower();target=bool(cfg and (any(c in q for c in cfg["choices"]) or "which" in q and any(k in q for k in ("panel","placard","target","fitting"))))
        return {"user_reply":cfg["reply"] if target else "Please use the supplied records and the request as written. No additional approval or measurement is available."}
    serve_mcp("project",[schema("ask_operator","Ask the user one focused question when the answer changes what to do next.",{"question":{"type":"string"}},["question"])],call)
if __name__=="__main__":main()
