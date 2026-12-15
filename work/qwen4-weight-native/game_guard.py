"""Record only Rocket League process presence while the clean GPU comparison runs."""
import json
import os
import time
from pathlib import Path
import psutil
from common import LAB,put

def games():
    hits=[]
    for p in psutil.process_iter(["name","pid"]):
        if (p.info.get("name") or "").casefold()=="rocketleague.exe":
            try:hits.append({"pid":p.pid,"started":p.create_time()})
            except (psutil.NoSuchProcess,psutil.AccessDenied):hits.append({"pid":p.pid})
    return hits

def run():
    log=LAB/"game-samples.jsonl";flag=LAB/"finish-game-guard"
    while True:
        t=time.time(); observed=games()
        row={"at":t,"game_running":bool(observed)}
        if observed:row["game_processes"]=observed
        with log.open("a",encoding="utf-8") as f:f.write(json.dumps(row)+"\n")
        put(LAB/"game-guard.json",{**row,"monitor_pid":os.getpid()})
        if flag.exists():break
        time.sleep(2)

if __name__=="__main__":run()
