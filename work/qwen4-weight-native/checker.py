from pathlib import Path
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
