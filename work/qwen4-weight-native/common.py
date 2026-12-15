import hashlib
import json
import os
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LAB = HERE / "lab"
NATIVE = Path(os.environ["LOCALAPPDATA"]) / "Qwen Code Desktop"
LIVE = LAB / "clean-desktop-work"
PROJECT = LIVE
PROFILE = LAB / "qwen-home"
RUNTIME = LAB / "qwen-runtime"
UPSTREAM = "http://127.0.0.1:18187"
PORT = 18186
LIMIT = 90
ARMS = {"D0": (False, False), "D1": (False, True), "H0": (True, False), "H1": (True, True)}

def read(path):
    return Path(path).read_text(encoding="utf-8-sig")

def get(path):
    return json.loads(read(path))

def put(path, value):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    temp = p.with_name(p.name + f".{os.getpid()}.{time.monotonic_ns()}.tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(p)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def catalog():
    rows = []
    for name in ("math","code","research"):
        rows.extend(get(HERE/"exam"/name/"cases.json"))
    return {row["id"]:row for row in rows}
