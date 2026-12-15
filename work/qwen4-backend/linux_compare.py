"""Run both checkpoint arms on the same WSL-native CUDA build without the Windows file redirector."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from compare_weights import GROUPS,SYSTEM,make_task,extract,Checks,public_case,CODING
from experiment import HERE,OUT,PUBLIC,read,write,stamp,get,post,sha,production_warm
from linux_runtime import prepare,ENGINE
from stock_ranges import stage,DATA,STAGE
from stock_view import WSL,mount,path_in_linux

START=HERE/"direct-comparison-linux"
def freeze():
    path=OUT/"weight-platform-note.json"
    assert not path.exists() and not START.exists()
    protocol=read(OUT/"stock-comparison-protocol.json")
    inputs={t:make_task(t)[0] for group in GROUPS for t in group}
    assert {k:sha(v.encode()) for k,v in inputs.items()}==protocol["task_sha256"]
    write(HERE/"linux-comparison-inputs.json",{"system":SYSTEM,"groups":protocol["groups"],"weight_order":protocol["weight_order"],"inputs":inputs})
    write(path,{"frozen_utc":stamp(),"trigger":"Windows could map a toy file and read real tensor boundaries. Its WSL file service then terminated at full-model warm-up, with Windows Application Error event 1000 for wslservice.exe, code c00000fd. Zero answers were produced in that preliminary run.",
               "change":"Run both checkpoints using the pinned Linux x86_64 release of RustingStrata 1.8.0 and NVRTC 13.3.33 under Ubuntu WSL2 on the same RTX 4060. Both read the same user-owned, read-only FUSE view inside Linux. The Windows redirector is outside this inference path. Keep the same task bytes, ordering, generation options, matching of resident slots, repeat control, independent graders, and Windows-side GPU restoration. Heavier file access makes the measured wall time unsuitable for native Windows performance comparisons.",
               "engine_sha256":"a869c3a98a72d4346dab02f3dc69230656793c291acff26c930dd0d7bff0ccbb",
               "official_nvrtc_wheel_sha256":"82530788b8c6164a54d3fd9ae8bcca8893d397c4aeb998861982a03bbe41e204",
               "source_sha256":{n:sha((HERE/n).read_bytes()) for n in ("vm_compare.py","linux_compare.py","linux_runtime.py")}})
    print("Recorded the matched host change before collecting Linux answers.",flush=True)

def work():
    note=read(OUT/"weight-platform-note.json")
    assert note["source_sha256"]=={n:sha((HERE/n).read_bytes()) for n in note["source_sha256"]}
    tasks=read(HERE/"linux-comparison-inputs.json")
    assert {k:sha(v.encode()) for k,v in tasks["inputs"].items()}==read(OUT/"stock-comparison-protocol.json")["task_sha256"]
    version,nvrtc=prepare();first,second,data,index=stage()
    START.mkdir(exist_ok=True);grader=Checks()
    with mount(first,second,data,index,windows_bridge=False) as (_,view):
        assert get(PUBLIC,"/health").get("waiting",0)==0
        try:
            assert post(PUBLIC,"/api/unload",{},240)["success"]
            args=WSL+["python3","-u",path_in_linux(HERE/"vm_compare.py"),view]+[path_in_linux(p) for p in
                  (first,second,data,index,ENGINE,nvrtc,HERE/"linux-comparison-inputs.json",START)]
            subprocess.run(args,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
        finally:
            write(OUT/"stock-comparison-restoration.json",production_warm())
    results=[]
    for no,group in enumerate(GROUPS):
        for weight in tasks["weight_order"][no]:
            for key in group:
                for mode in ("direct","high"):
                    row=read(START/f"{no+1}-{weight}"/f"{key}-{mode}.json")
                    _,doc=make_task(key);raw=extract(key,row["answer"])
                    row.update(kind="coding" if key in CODING else "research",grade=grader.hidden(key,public_case(key),doc,raw),artifact_sha256=sha(raw))
                    results.append(row)
    assert len(results)==32
    write(OUT/"stock-comparison-results.json",{"platform":"Ubuntu WSL2, same physical RTX 4060, matching official Linux CUDA binary","engine_version":version,
          "observer":"The current Windows workspace supplied frozen benign prompts and independent graders. All inference sockets stayed on Linux loopback.",
          "runs":results,"completed_utc":stamp()})
    if DATA.resolve().parent==STAGE.resolve() and DATA.stat().st_size==read(OUT/"weight-audit.json")["comparison_ranges_bytes"]:
        DATA.unlink()
        print("Released temporary public stock ranges.",flush=True)
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--freeze",action="store_true")
    if parser.parse_args().freeze:freeze()
    else:work()
