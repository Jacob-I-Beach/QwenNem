"""Check a benign published patch at its pinned commit, independent of any benchmark score."""
import ast
import hashlib
import re
import subprocess
import time
from urllib.parse import quote
from pathlib import Path
import curriculum_inputs as ci
import study as st
from workspace_tools import safe_path

def path_set(diff):
    paths=[]
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            m=re.fullmatch(r"diff --git a/([A-Za-z0-9_. /-]+) b/([A-Za-z0-9_. /-]+)",line)
            if not m or m[1]!=m[2]:return []
            paths.append(m[1])
    return list(dict.fromkeys(paths))

def witness():
    rows=st.get(ci.DATA/"swe.json");candidates=[]
    for r in rows:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",r.get("repo","")) or not re.fullmatch(r"[0-9a-f]{7,40}",r.get("base_commit","")):continue
        patch=r.get("patch") or "";test=r.get("test_patch") or "";paths=path_set(patch);tpaths=path_set(test)
        if paths and tpaths and len(paths)+len(tpaths)<=7 and len(patch)+len(test)<90000 and all(p.endswith(".py") for p in paths+tpaths):
            candidates.append((len(patch)+len(test),r,paths,tpaths))
    items=[]
    for _,r,paths,tpaths in sorted(candidates,key=lambda c:(c[0],c[1]["instance_id"])):
        root=ci.DATA/"patch-witness"/(r["instance_id"]+"-"+str(time.time_ns()));root.mkdir(parents=True)
        try:
            def git(*args):
                result=subprocess.run(["git","-c","core.autocrlf=false",*args],cwd=root,text=True,capture_output=True,timeout=20)
                if result.returncode:raise RuntimeError(result.stderr.strip()[:320])
            git("init","--quiet")
            before={}
            for path in sorted(set(paths+tpaths)):
                dst=safe_path(root,path)
                diff=r["patch"]+"\n"+r["test_patch"]
                if "--- /dev/null\n+++ b/"+path in diff:continue
                url="https://raw.githubusercontent.com/"+r["repo"]+"/"+r["base_commit"]+"/"+quote(path)
                raw,_=ci.bounded(url,1_600_000);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
                before[path]=st.filehash(dst)
            changes={}
            for part in ("patch","test_patch"):
                file=root/(part+".diff");file.write_bytes(r[part].replace("\r\n","\n").encode())
                git("apply","--whitespace=nowarn","--check",str(file))
                git("apply","--whitespace=nowarn",str(file))
                changes[part]=st.filehash(file)
            files={p:st.filehash(safe_path(root,p)) for p in sorted(set(paths+tpaths)) if safe_path(root,p).exists()}
            for p in files:ast.parse(safe_path(root,p).read_bytes(),filename=p)
            git("apply","--reverse","--check",str(root/"test_patch.diff"))
            items.append({"id":r["instance_id"],"repo":r["repo"],"base_commit":r["base_commit"],"source_patch_paths":paths,
                          "upstream_test_paths":tpaths,"source_hashes":before,"patched_hashes":files,"diff_hashes":changes,
                          "root":root.relative_to(st.HERE).as_posix(),"mechanical_patch_and_test_patch_applied":True,"all_changed_python_parsed":True,
                          "official_repo_tests_executed":False})
            break
        except Exception as exc:
            items.append({"id":r["instance_id"],"error":str(exc)[:300]})
    st.put(st.OUT/"public-patch-witness.json",{"utc":st.now(),"eligible":len(candidates),"attempts":items,
           "scope":"Mechanical checkout-to-patch consistency and Python syntax in new copies. A successful patch application is not a passed repository test or a student repair."})
    print("SWE ordinary-patch witness",[(x["id"],x.get("mechanical_patch_and_test_patch_applied",False)) for x in items],flush=True)

if __name__=="__main__":witness()
