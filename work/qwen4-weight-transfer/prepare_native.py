"""Reuse the tested Desktop study interfaces in an isolated workspace for this frozen comparison."""
from pathlib import Path
import shutil
from study import HERE,ROOT,OUT,get,put,sha

def main():
    locked=get(OUT/"candidate-lock.json")
    assert sha(OUT/"candidate/mixer.q8")==locked["candidate_sha256"]
    original=ROOT/"work/qwen4-four-way";dest=ROOT/"work/qwen4-weight-native";dest.mkdir(exist_ok=True)
    for n in ("prepare.py","controller.py","native-entry.cjs","game_guard.py","supervise_guard.py","close-owned-desktop.ps1"):
        shutil.copyfile(original/n,dest/n)
    common=(original/"common.py").read_text(encoding="utf-8").replace("127.0.0.1:8097","127.0.0.1:18187").replace("PORT = 18196","PORT = 18186")
    (dest/"common.py").write_text(common,encoding="utf-8")
    gate=(original/"gateway.py").read_text(encoding="utf-8").replace('"127.0.0.1",8097','"127.0.0.1",18187')
    (dest/"gateway.py").write_text(gate,encoding="utf-8")
    launch=(original/"launch.ps1").read_text(encoding="utf-8").replace("127.0.0.1:18196","127.0.0.1:18186")
    (dest/"launch.ps1").write_text(launch,encoding="utf-8")
    loop=(original/"worker.py").read_text(encoding="utf-8").split("def handle(api,instruction):")[0]
    (dest/"agent_loop.py").write_text(loop,encoding="utf-8")
    shutil.copyfile(original/"checker.py",dest/"core_checker.py")
    (dest/"checker.py").write_text('''from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import core_checker as core
sys.path.insert(0,str(HERE.parent/"qwen4-weight-transfer/scoring-support"))
from public_checker import public_code
original=core.checked
def check(arguments,case_id,project):
    if arguments.get("mode")=="examples":return public_code(case_id,project)
    return original(arguments,case_id,project)
core.checked=check
if __name__=="__main__":core.serve_mcp("verifier",[core.SPEC],core.dispatch)
''',encoding="utf-8")
    (dest/"worker.py").write_text('''from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/"qwen4-weight-transfer"))
def handle(api,instruction):
    if instruction["op"]!="evaluate":raise ValueError("Unknown transfer job")
    import importlib,eval_driver
    return importlib.reload(eval_driver).main_job(api)
''',encoding="utf-8")
    put(HERE/"native-evaluation-methods.json",{p.name:sha(p) for p in dest.iterdir() if p.is_file() and p.suffix in (".py",".ps1",".cjs")})
    print("Prepared the native Desktop evaluation against the frozen tensor",locked["candidate_sha256"])

if __name__=="__main__":main()
