"""Exercise the precise registered local image MCP command with a real safe image request."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import sys

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
out=ROOT/"outputs/Local-image-models"
profile=json.loads((ROOT/"outputs/Qwen4-local/state/qwen-desktop-profile/settings.json").read_text(encoding="utf-8-sig"))
tool=profile["mcpServers"]["local_images"]
prompt="A candid realistic photograph of a fictional adult bicycle mechanic in a navy work shirt holding a small wrench next to a bicycle wheel. Natural workshop window lighting, ordinary skin texture and fine wrinkles, hands in view, unposed expression, no text."
requests=[{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"local-verification","version":"1"}}},
          {"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}},
          {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"generate","arguments":{"model":"photo","prompt":prompt,"width":768,"height":768,"seed":413219}}}]
raw="".join(json.dumps(r)+"\n" for r in requests).encode()
proc=subprocess.run([tool["command"],*tool["args"]],input=raw,capture_output=True,timeout=600,
                    cwd=out,creationflags=subprocess.CREATE_NO_WINDOW)
if proc.returncode:raise RuntimeError(proc.stderr.decode(errors="replace")[-640:])
data=[json.loads(l) for l in proc.stdout.decode("utf-8").splitlines()]
assert [r["id"] for r in data]==[1,2,3] and data[1]["result"]["tools"][0]["name"]=="generate"
if data[2]["result"]["isError"]:raise ValueError(data[2]["result"]["content"][0]["text"])
r=json.loads(data[2]["result"]["content"][0]["text"]);img=Path(r["image"]).resolve()
assert img.is_relative_to((out/"generations").resolve()) and img.is_file() and r["size"]==[768,768]
assert hashlib.sha256(img.read_bytes()).hexdigest()==r["sha256"]
rec=json.loads(img.with_suffix(".json").read_text())
assert rec["text_model_reloaded"]=="qwen4-local"
from urllib.request import urlopen
assert json.load(urlopen("http://127.0.0.1:8097/health",timeout=5))["status"]=="ok"
meta={"registered_tool":"local_images.generate","via":"the actual configured stdio MCP server, invoked by the local verification client",
      "desktop_distribution_connected":True,"sample":img.relative_to(out).as_posix(),"prompt":prompt,"sha256":r["sha256"],
      "elapsed_s":r["elapsed_s"],"resolution":r["size"],"text_restored":rec["text_model_reloaded"]}
(out/"mcp-check.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")
print("Verified the actual MCP render, PNG, and original text-model reload.",meta["sample"],r["elapsed_s"],flush=True)
