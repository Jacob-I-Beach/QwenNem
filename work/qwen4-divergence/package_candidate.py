"""Deliver the small optional hybrid, verify every region and test the ordinary user entry point."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from prepare_hybrid import OUT,ROOT,HERE,read,recipe,materialize,sha_file

def build():
    rec=recipe();dest=OUT/"optional-hybrid"
    if not dest.exists():materialize(rec,dest)
    bind=read(dest/"bindings.json");data=dest/bind["source"]
    assert set(bind["tensors"])=={r["name"] for r in rec["regions"]} and data.stat().st_size==rec["range_bytes"]
    with data.open("rb") as f:
        for region in rec["regions"]:
            v=bind["tensors"][region["name"]];assert v["span"]==region["span"] and v["dims"]==region["dims"] and v["ty"]==region["ty"]
            f.seek(v["offset"]);h=hashlib.sha256();left=v["span"]
            while left:
                block=f.read(min(left,4*2**20));assert block;h.update(block);left-=len(block)
            assert h.hexdigest()==region["sha256"]
    shutil.copy2(ROOT/"outputs/Qwen4-local/models/LICENSE-2.0.txt",dest/"LICENSE-2.0.txt")
    shutil.copy2(HERE/"ask_candidate.py",dest/"ask_candidate.py")
    (dest/"Try Mixer Hybrid.cmd").write_text('@echo off\npython "%~dp0ask_candidate.py"\nset "hybridStatus=%errorlevel%"\npause\nexit /b %hybridStatus%\n',encoding="ascii")
    (dest/"README.txt").write_text("Optional local mixer-output hybrid for Qwen4-35B-A3B\n\n"
        "On this desktop, open Try Mixer Hybrid.cmd and enter a question. The one-turn research launcher uses the normal installed edited weights plus the checked tensor data in this folder. It temporarily releases the everyday server's GPU, asks the question on loopback, then warms the ordinary server again. The default allocation is 135,168 tokens with Q8 attention memory. Add --short-profile for the separate 12,288-token setup used in the tensor-family comparison. The everyday assistant has its own launcher.\n\n"
        "Use python ask_candidate.py --prompt \"your question\" for a scripted run, or --prompt-file followed by a local UTF-8 text file for a document. Add --thinking for high thinking. The output budget defaults to 512. The long experiment used --thinking --max-tokens 2304 --thinking-budget 1408. The optional model has no project tool calls in this research profile. Input and output share the context allocation.\n\n"
        "Base text model: Qwen/Qwen4-35B-A3B. Installed edited quant: SC117/Qwen4-35B-A3B-abliterated-UD-GGUF. Original tensor data: unsloth/Qwen4-35B-A3B-GGUF, revision "+rec["stock_revision"]+". The included data is a repack of the selected original tensor regions, with new file offsets. See selected-hybrid-recipe.json beside the folder for the named regions and SHA-256 values. The model material uses the accompanying Apache License 2.0. The code and launcher use the research runtime provided beside this folder. Uses RustingStrata by Vasyl Trefilov.\n",encoding="utf8")
    prior=read(dest/"receipt.json") if (dest/"receipt.json").exists() else {}
    receipt={"selected_mask":rec["selected_mask"],"data_bytes":data.stat().st_size,"data_sha256":sha_file(data),"bindings_sha256":sha_file(dest/"bindings.json"),
             "launcher_sha256":sha_file(dest/"Try Mixer Hybrid.cmd"),"client_sha256":sha_file(dest/"ask_candidate.py"),
             "region_count":len(rec["regions"]),"all_region_hashes_matched":True}
    if all(prior.get(k)==receipt[k] for k in ("data_sha256","bindings_sha256","launcher_sha256","client_sha256")):
        if "entry_smoke" in prior:receipt["entry_smoke"]=prior["entry_smoke"]
    (dest/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf8")
    return dest
def smoke():
    target=build();receipt=read(target/"receipt.json")
    if receipt.get("entry_smoke",{}).get("return_code")==0:
        print("The tested optional launcher, client and model ranges match their recorded hashes.",flush=True);return
    question="Reply only with the digit equal to 2 + 5."
    run=subprocess.run([os.environ["ComSpec"],"/d","/c","call","Try Mixer Hybrid.cmd"],
                       input=(question+"\r\n\r\n").encode("ascii"),cwd=target,capture_output=True,timeout=420,creationflags=subprocess.CREATE_NO_WINDOW)
    if run.returncode:raise RuntimeError(run.stderr.decode("utf8","replace")[-1050:])
    output=run.stdout.decode("utf8","replace")
    assert re.search(r"Your question for the local mixer hybrid:\s*(?:\*\*)?7(?:\*\*)?[.!]?\s*(?:\r?\n|$)",output),repr(output)
    receipt["entry_smoke"]={"prompt":question,"answer":"7","launcher":"Try Mixer Hybrid.cmd","return_code":run.returncode}
    (target/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf8")
    print("The optional .cmd launcher answered 7 and restored the normal server.",flush=True)
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--smoke",action="store_true")
    if p.parse_args().smoke:smoke()
    else:build()
