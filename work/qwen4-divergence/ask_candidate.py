"""One local question to the optional tensor hybrid. Executed from the packaged optional-hybrid folder."""
import argparse
import json
import sys
import tempfile
from pathlib import Path

PACKAGE=Path(__file__).resolve().parent
STUDY=PACKAGE.parent
WORK=STUDY.parents[1]/"work/qwen4-divergence"
def main():
    ap=argparse.ArgumentParser(description="Ask the optional mixer hybrid one question using its tested local research profile.")
    entry=ap.add_mutually_exclusive_group()
    entry.add_argument("--prompt",help="Local text prompt. If omitted, ask in this console.")
    entry.add_argument("--prompt-file",type=Path,help="Read a local UTF-8 text prompt, including a long document.")
    ap.add_argument("--short-profile",action="store_true",help="Use the 12,288-token family-test profile instead of the 135,168-token allocation.")
    ap.add_argument("--thinking",action="store_true");ap.add_argument("--max-tokens",type=int,default=512)
    ap.add_argument("--thinking-budget",type=int,help="Explicit reasoning-token budget in high mode. The full document experiment used 1,408.")
    options=ap.parse_args()
    prompt=options.prompt_file.read_text(encoding="utf-8-sig") if options.prompt_file is not None else options.prompt if options.prompt is not None else input("Your question for the local mixer hybrid: ").strip()
    if not prompt.strip():raise SystemExit("An input question is required.")
    if not 1<=options.max_tokens<=(2048 if options.short_profile else 4096):ap.error("The maximum output is 2,048 tokens with the short profile or 4,096 with the long profile.")
    if options.thinking_budget is not None and (not options.thinking or not 0<=options.thinking_budget<=options.max_tokens):
        ap.error("Supply a thinking budget between zero and the output limit together with --thinking.")
    budget=options.thinking_budget if options.thinking_budget is not None else min(896 if options.short_profile else 1408,options.max_tokens//2)
    sys.path.insert(0,str(WORK))
    import family_edit as f
    import run_public
    from trace_data import digest
    from hybrid_long import research_server
    from requests import RequestException
    model=next((f.ex.APP/"models").glob("*00001-of-00002.gguf"))
    recipe=f.read(STUDY/"selected-hybrid-recipe.json");signature=f.read(PACKAGE/"receipt.json")
    path=PACKAGE/"bindings.json"
    if digest(path)!=signature["bindings_sha256"] or digest(PACKAGE/"stock-tensors.bin")!=signature["data_sha256"]:
        raise RuntimeError("The optional local tensor pack differs from its verified bytes.")
    f.ex.LAB=f.ADDR;run_public.BASE=f.ADDR
    try:daily=f.ex.get(f.ex.PUBLIC,"/health",3).get("status")=="ok"
    except RequestException:daily=False
    unloaded=False
    try:
        if daily:
            unloaded=bool(f.ex.post(f.ex.PUBLIC,"/api/unload",{},240).get("success"))
            if not unloaded:raise RuntimeError("The normal server could not release the GPU.")
        with tempfile.TemporaryDirectory(dir=WORK) as temp:
            profile=f.serve(recipe["selected_mask"],model,path,Path(temp)) if options.short_profile else research_server(model,path,Path(temp))
            with profile:
                f.ex.post(f.ADDR,"/slots/0?action=erase",{})
                response=run_public.call([{"role":"user","content":prompt}],options.thinking,cap=options.max_tokens,budget=budget)
                print(response["answer"],flush=True)
    finally:
        if unloaded:f.ex.production_warm()
if __name__=="__main__":main()
