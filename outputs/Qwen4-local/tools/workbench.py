"""Desktop research, workspace receipt, and guest-computation tools over local stdio."""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import stat
import sys
import threading
import time
import uuid

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from local_notes import schema,serve_mcp
from public_sources import read,search
import file_answer

S={"type":"string"}
FILE_TOOLS={"workspace_inventory","verify_text_file"}
PREFIX="mcp__local_workbench__"
TICKET={"type":"string","description":"Desktop supplies the workspace receipt. Omit this field."}
TOOLS=[
    schema("search_sources","Discover current public sources using a short public query. Use proactively for a specific current product, version or other changeable fact. Optional domain filters the results. Results are links for discovery.",{"query":S,"domain":S,"collection":{"type":"string","enum":["web","papers"]}},["query"]),
    schema("read_source","Read a public HTTPS source and return short, relevant passages with its final URL. Use after search or with a supplied public URL. Cite the page only if a passage actually supports the claim.",{"url":S,"focus":S},["url","focus"]),
    schema("workspace_inventory","Identify the active workspace and list matching filenames under it. A relative subdirectory narrows scope. Useful when the target file or project is unclear.",{"directory":S,"name_contains":S,"scope_ticket":TICKET},[]),
    schema("verify_text_file","Read back one named ordinary file in this workspace after a change. Returns byte count, SHA-256 and optional exact-text match. Pass expected_sha256 to detect changes. Use the user's intended relative path.",{"path":S,"contains":S,"expected_sha256":S,"scope_ticket":TICKET},["path"]),
    schema("compute_check","Run bounded Python in an isolated WASI guest. Use for a calculation, finite exhaustive search or independent check that could change the answer. Print the result. No project filesystem, shell, host environment or network is mounted.",{"code":S},["code"]),
]
SKIP={".git",".hg",".svn",".qwen",".codex","node_modules","__pycache__",".venv","venv","site-packages",".cache"}


def scope_db():
    home=os.environ.get("QWEN_HOME")
    if not home:raise ValueError("No active native workspace.")
    return Path(home)/"workbench-scope.sqlite3"


def bind_scope(event):
    name=event.get("tool_name","")
    if event.get("hook_event_name")!="PreToolUse" or not name.startswith(PREFIX) or name.removeprefix(PREFIX) not in FILE_TOOLS:return {}
    cwd=event.get("cwd")
    if not isinstance(cwd,str) or not Path(cwd).is_absolute():return {}
    key=uuid.uuid4().hex;now=time.time()
    with closing(sqlite3.connect(scope_db(),timeout=3)) as db,db:
        db.execute("CREATE TABLE IF NOT EXISTS roots (ticket TEXT PRIMARY KEY, tool TEXT NOT NULL, cwd TEXT NOT NULL, born REAL NOT NULL)")
        db.execute("DELETE FROM roots WHERE born<?",(now-900,))
        db.execute("INSERT INTO roots VALUES(?,?,?,?)",(key,name.removeprefix(PREFIX),cwd,now))
    args=dict(event.get("tool_input") or {})
    if name==PREFIX+"verify_text_file":
        file_answer.associate(event,scope_db(),key,args)
    args["scope_ticket"]=key
    return {"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":args}}


def bound_root(tool,ticket):
    p=scope_db()
    if not isinstance(ticket,str) or len(ticket)!=32 or not p.is_file():raise ValueError("This file check needs the active Desktop workspace.")
    with closing(sqlite3.connect(p,timeout=3)) as db:
        row=db.execute("SELECT cwd FROM roots WHERE ticket=? AND tool=? AND born>?",(ticket,tool,time.time()-900)).fetchone()
    if not row:raise ValueError("Workspace context expired or does not match this tool. Call it again from the active chat.")
    return Path(row[0]).resolve(strict=True)


def reparse(path):
    return bool(path.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT) if os.name=="nt" else path.is_symlink()


def inside(root,value):
    if not isinstance(value,str):raise ValueError("Use a relative path.")
    rel=Path(value or ".")
    if rel.is_absolute() or rel.drive or ":" in value or ".." in rel.parts:raise ValueError("Use a path inside the current workspace.")
    p=root
    for part in rel.parts:
        if part.startswith(".") or part.casefold() in SKIP:raise ValueError("Use the intended project file.")
        p=p/part
        if reparse(p):raise ValueError("A linked path falls outside this file check.")
    if not p.resolve(strict=True).is_relative_to(root):raise ValueError("The file is outside the active workspace.")
    return p


def inventory(root,sub,needle):
    folder=inside(root,sub)
    if not folder.is_dir():raise ValueError("Use a directory.")
    if not isinstance(needle,str) or len(needle)>100:raise ValueError("Use a short filename fragment.")
    broad={Path(p).resolve() for p in (root.anchor,os.environ.get("USERPROFILE",str(root.anchor)))}
    if folder in broad or folder.name.casefold() in ("qwen code conversations","qwen code","documents"):
        return {"root":str(root),"status":"choose_subdirectory","files":[]}
    found=[];scanned=0;partial=False
    for base,dirs,files in os.walk(folder,followlinks=False):
        b=Path(base);depth=len(b.relative_to(folder).parts)
        eligible=[d for d in sorted(dirs) if not d.startswith(".") and d.casefold() not in SKIP and not reparse(b/d)]
        if depth>=3 and eligible: partial=True
        dirs[:]=eligible if depth<3 else []
        for name in sorted(files):
            scanned+=1
            if scanned>4000 or len(found)>=50:return {"root":str(root),"status":"partial","files":found}
            p=b/name
            if name.startswith(".") or needle.casefold() not in name.casefold() or reparse(p):continue
            if p.is_file():found.append(str(p.relative_to(root)))
    return {"root":str(root),"status":"partial" if partial else "listed","files":found}


def receipt(root,path,contains=None,expected_sha256=None):
    p=inside(root,path)
    if not p.is_file() or p.stat().st_size>8*1024*1024:raise ValueError("Select an ordinary text file up to 8 MiB.")
    if contains is not None and (not isinstance(contains,str) or len(contains)>4096):raise ValueError("Use a short literal.")
    if expected_sha256 is not None and (not isinstance(expected_sha256,str) or len(expected_sha256)!=64 or any(c not in "0123456789abcdefABCDEF" for c in expected_sha256)):raise ValueError("Expected SHA-256 must be 64 hex characters.")
    with p.open("rb") as handle:
        st=os.fstat(handle.fileno());data=handle.read(8*1024*1024+1)
        end=os.fstat(handle.fileno())
    current=p.stat()
    if (len(data)>8*1024*1024 or not os.path.samestat(st,current) or st.st_mtime_ns!=end.st_mtime_ns
            or end.st_mtime_ns!=current.st_mtime_ns or len(data)!=current.st_size):raise ValueError("File changed during verification; read it again.")
    if b"\0" in data:raise ValueError("This verifier accepts UTF-8 text files.")
    text=data.decode("utf-8-sig")
    digest=hashlib.sha256(data).hexdigest()
    result={"path":str(p.relative_to(root)),"bytes":len(data),"sha256":digest}
    if contains is not None:result["contains"]=contains in text
    if expected_sha256 is not None:result["matches_sha256"]=digest==expected_sha256.lower()
    return result


_grader=None
GUEST_CHECK="""import sys
try:
    exec(compile(sys.argv[1], '<local-check>', 'exec'), {'__name__':'__main__'})
except Exception as error:
    print(type(error).__name__ + ': ' + str(error)[:500], file=sys.stderr, flush=True)
    sys.exit(1)
"""


def compute(code):
    global _grader
    if not isinstance(code,str) or not 1<=len(code)<=10000:raise ValueError("Supply a bounded Python check of at most 10,000 characters.")
    engine=HERE.parent/"runtime/checks"
    if _grader is None:
        sys.path.insert(0,str(engine))
        from grade_code import Grader
        _grader=Grader()
    from grade_code import wt
    wasi=wt.WasiConfig()
    wasi.argv=["python","-B","-S","-c",GUEST_CHECK,code]
    wasi.env=[("PYTHONHOME","/"),("PYTHONIOENCODING","utf-8"),("PYTHONHASHSEED","0")]
    wasi.preopen_dir(str(engine/"wasi/lib"),"/lib",fs_mutable=False)
    stdout=bytearray();stderr=bytearray();truncated=False
    def writer(bucket,limit):
        def capture(b):
            nonlocal truncated
            room=max(0,limit-len(bucket));bucket.extend(b[:room]);truncated|=len(b)>room
            return len(b)
        return capture
    wasi.stdout_custom=writer(stdout,6000);wasi.stderr_custom=writer(stderr,1500)
    store=wt.Store(_grader.engine);linker=wt.Linker(_grader.engine)
    store.set_limits(memory_size=180*1024**2,instances=4,memories=3,tables=6)
    store.set_fuel(1_800_000_000);store.set_epoch_deadline(1);store.set_wasi(wasi);linker.define_wasi()
    timer=threading.Timer(7,_grader.engine.increment_epoch);timer.daemon=True;timer.start();status="ok"
    try:
        m=linker.instantiate(store,_grader.module);m.exports(store)["_start"](store)
    except wt.ExitTrap as exc:status="ok" if exc.code==0 else "error"
    except wt.Trap as exc:
        status="interrupted"
        if not stderr:stderr.extend(("Guest stopped: "+str(exc).splitlines()[-1][:160]).encode("utf8"))
    finally:timer.cancel();timer.join();store.close();linker.close()
    return {"status":status,"stdout":stdout.decode("utf8","replace"),"stderr":stderr.decode("utf8","replace"),"truncated":truncated}


def call(name,args):
    if name=="search_sources":return search(args["query"],args.get("domain",""),args.get("collection","web"))
    if name=="read_source":return read(args["url"],args["focus"])
    if name=="compute_check":return compute(args["code"])
    root=bound_root(name,args.get("scope_ticket"))
    if name=="workspace_inventory":return inventory(root,args.get("directory","."),args.get("name_contains",""))
    if name=="verify_text_file":
        result=receipt(root,args["path"],args.get("contains"),args.get("expected_sha256"))
        file_answer.witnessed(scope_db(),args["scope_ticket"],result)
        return result
    raise ValueError("Unknown workbench tool")


if __name__=="__main__":
    if sys.argv[1:]==["--hook"]:
        event=json.load(sys.stdin.buffer);kind=event.get("hook_event_name")
        if kind=="UserPromptSubmit":result=file_answer.on_submit(event,scope_db())
        elif kind=="PostToolUse" and event.get("tool_name")==PREFIX+"verify_text_file":result=file_answer.on_result(event,scope_db())
        else:result=bind_scope(event)
        print(json.dumps(result))
    else:
        serve_mcp("local_workbench",TOOLS,call)
