from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/"qwen4-weight-transfer"))
def handle(api,instruction):
    if instruction["op"]!="evaluate":raise ValueError("Unknown transfer job")
    import importlib,eval_driver
    return importlib.reload(eval_driver).main_job(api)
