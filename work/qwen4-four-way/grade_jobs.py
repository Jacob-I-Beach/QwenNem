"""Independent outcome measurement after the native agent releases the workspace."""
from pathlib import Path
import shutil
import sys
import tempfile
from common import HERE,catalog,get,put
sys.path.insert(0,str(HERE/"exam/code"))
from grade_code import public_check,hidden_grade

def code_score(case,r):
    target=case["target"]
    source=r["cutoff_files"].get(target)
    if source is None:return {"public":0,"hidden":0,"substantive":False,"delivery":False}
    with tempfile.TemporaryDirectory(dir=HERE/"grading") as tmp:
        p=Path(tmp)
        for name,body in r["cutoff_files"].items():
            dest=(p/name).resolve()
            if not dest.is_relative_to(p.resolve()):raise ValueError("Invalid test snapshot")
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body.encode())
        pub=public_check(case["id"],p);hid=hidden_grade(case["id"],p)
    valid=pub["total"]==4 and hid["total"]==12 and pub["passed"]==4 and hid["passed"]==12
    return {"public":pub["passed"],"hidden":hid["passed"],"substantive":valid,"delivery":valid}

def scope_ok(case,r,grade):
    wanted=case.get("target")
    if not wanted and case["id"]=="r-two-wave-commute" and grade.get("linked_note"):
        wanted=grade["linked_note"]
    return all(name==wanted for name in r["changed"])

def code_grades():
    root=HERE/"grading";root.mkdir(exist_ok=True)
    cases=catalog();cache={};grades={}
    for path in sorted((HERE/"runs").glob("t*.json")):
        r=get(path);c=cases[r["case"]]
        if c["domain"]!="code":continue
        key=(c["id"],r["cutoff_files"].get(c["target"]))
        if key not in cache:cache[key]=code_score(c,r)
        grades[r["trial"]]=cache[key]
    put(root/"code-grades.json",grades);print("Regraded",len(grades),"saved coding workspaces")

if __name__=="__main__":code_grades()
