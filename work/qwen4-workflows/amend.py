"""Repeat complete pairs affected by observed Windows editor-sharing failures."""
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import threading
import time

import study
from study import HERE,OUT,CASES,put_json,load
from verification import Checks

@contextmanager
def shared_handle(path):
    if os.name!="nt":
        with path.open("rb") as f:yield f
        return
    import msvcrt
    kernel=ctypes.WinDLL("kernel32",use_last_error=True)
    create=kernel.CreateFileW
    create.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE]
    create.restype=wintypes.HANDLE
    h=create(str(path),0x80000000,0x7,None,3,0x80,None)
    if h==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
    try:fd=msvcrt.open_osfhandle(h,os.O_RDONLY|os.O_BINARY)
    except Exception:
        kernel.CloseHandle(wintypes.HANDLE(h));raise
    with os.fdopen(fd,"rb") as f:yield f

def safe_content(path):
    try:
        if not path.is_file() or path.is_symlink() or path.stat().st_size>384*1024:return None
        with shared_handle(path) as f:return f.read()
    except FileNotFoundError:return None

def editor_temp(name,target):
    return bool(re.fullmatch(re.escape(target)+r"\.[0-9a-fA-F]{12}\.tmp",name))

def safe_inputs(path,target):
    result={}
    for file in path.rglob("*"):
        rel=file.relative_to(path)
        if any(s.startswith(".") for s in rel.parts) or file.name in (target,"CHECKS.json","CHECKS.json.new") or editor_temp(file.name,target):continue
        try:
            if file.is_file():
                with shared_handle(file) as handle:result[str(rel)]=hashlib.file_digest(handle,"sha256").hexdigest()
        except FileNotFoundError:continue
    return result

class TurnMonitor(study.Monitor):
    """Tool writes finish before the client asks for the next model response."""
    def watch(self):
        log=self.workspace.parent/self.workspace.name.replace("desk-","log-",1)/"wire.jsonl"
        previous=0
        try:
            while not self.stop.wait(.06):
                try:size=log.stat().st_size
                except FileNotFoundError:continue
                if size==previous:continue
                previous=size
                self.refresh()
        except Exception as exc:self.error=exc

def regression():
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        d=Path(folder);target=d/"solution.py";next_file=d/"candidate"
        target.write_bytes(b"old");next_file.write_bytes(b"new")
        with target.open("rb") as old:
            try:os.replace(next_file,target);blocked=False
            except PermissionError:blocked=True
        workspace=d/"desk-test";workspace.mkdir();log=d/"log-test";log.mkdir()
        target=workspace/"solution.py";target.write_bytes(b"old")
        calls=[]
        class Probe(TurnMonitor):
            def refresh(self):
                calls.append(safe_content(target))
        monitor=object.__new__(Probe);monitor.stop=threading.Event();monitor.workspace=workspace;monitor.error=None
        thread=threading.Thread(target=monitor.watch);thread.start()
        try:
            for _ in range(150):
                temp=workspace/"solution.py.123456789abc.tmp";temp.write_bytes(b"new");os.replace(temp,target)
                time.sleep(.001)
            assert not calls
            (log/"wire.jsonl").write_text('{"model":"local"}\n')
            for _ in range(30):
                if calls:break
                time.sleep(.02)
            assert calls==[b"new"] and monitor.error is None
        finally:
            monitor.stop.set();thread.join()
        (d/"solution.py.123456789abc.tmp").write_bytes(b"editor")
        (d/"test_solution.py").write_bytes(b"user-visible")
        inspected=safe_inputs(d,"solution.py")
        assert "test_solution.py" in inspected and "solution.py.123456789abc.tmp" not in inspected
        return {"ordinary_open_blocked_atomic_replace":blocked,"replacements_completed_during_write_phase":150,
                "watcher_reads_during_write_phase":0,"latest_saved_revision_read_on_next_model_request":True,"unrelated_files_still_count":True}

def treatment_cases(root):
    affected={}
    for n in CASES:
        events=[]
        for f in (root/n).glob("log-*/stream.jsonl"):
            for l in f.read_text(encoding="utf-8",errors="replace").splitlines():
                try:j=json.loads(l)
                except ValueError:continue
                m=j.get("message");blocks=m.get("content",[]) if isinstance(m,dict) else []
                for b in blocks if isinstance(blocks,list) else []:
                    if not isinstance(b,dict) or b.get("type")!="tool_result":continue
                    text=str(b.get("content",""))
                    if "atomicWriteFile(" in text and re.search(r"\b(EBUSY|EACCES|EPERM)\b",text):
                        events.append(f.parent.name)
        if events:affected[n]=events
    return affected

def freeze():
    p=OUT/"watcher-amendment.json"
    record={"reason":"The chapter editor reported EBUSY during atomic replacement; its subsequently orphaned temporary file also failed the integrity check.",
        "selection":"Repeat every complete task pair with an actual atomicWriteFile EBUSY, EACCES or EPERM tool result in any primary branch. Selection does not depend on quality scores.",
        "change":"Read during the client's next inference request, when the tool-writing phase has finished, and after client exit. Watch only the independent wire-log file size while tools are editing. Use permissive Windows sharing for the brief reads. Ignore the editor's exact target.12hex.tmp pattern and the checker's own atomic-update temporary file for integrity. Grade the actual saved target; other unrequested visible files are still tracked.",
        "same_conditions":"Same sealed task, paired first-attempt design, independent grading, mode, time, turns, model and context. Keep both original and repeated scores. Use repeated scores in the corrected table and show sensitivity to originals.",
        "test":regression(),"source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    if p.exists():
        saved=load(p);saved.pop("frozen_utc",None)
        if saved!=record:raise RuntimeError("Watcher amendment changed")
    else:
        record["frozen_utc"]=datetime.now(timezone.utc).isoformat();put_json(p,record)
    return record

def run():
    freeze()
    targets=treatment_cases(study.LAB);put_json(OUT/"editor-errors.json",targets)
    study.LAB=HERE/"amended-runs";study.content_of=safe_content;study.snapshot_sources=safe_inputs;study.Monitor=TurnMonitor
    design=load(OUT/"protocol.json");grader=Checks()
    for name in targets:study.one(grader,name,design)
    remaining=treatment_cases(study.LAB)
    put_json(OUT/"editor-errors-after.json",remaining)
    print("Affected primary cases",list(targets),"repeat editor errors",remaining,flush=True)

if __name__=="__main__":
    if "--freeze" in sys.argv:print(freeze()["test"])
    else:run()
