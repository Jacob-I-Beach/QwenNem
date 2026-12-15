"""Watch only Rocket League presence during the remaining study replays."""
import json
from pathlib import Path
import time
import psutil
from curriculum import HERE,OUT,put

def running():
    result=[]
    for p in psutil.process_iter(["name","pid"]):
        if (p.info["name"] or "").casefold()=="rocketleague.exe":
            try:result.append({"started":p.create_time()})
            except (psutil.AccessDenied,psutil.NoSuchProcess):result.append({})
    return result
def watch():
    path=HERE/"game-presence.jsonl"
    with path.open("a",encoding="utf8",buffering=1) as f:
        while True:
            f.write(json.dumps({"at":time.time(),"instances":running()})+"\n")
            if (HERE/"finish-game-watch").exists():return
            time.sleep(1)
def audit():
    samples=[json.loads(l) for l in (HERE/"game-presence.jsonl").read_text(encoding="utf8").splitlines() if l.strip()]
    intervals=[]
    for s in samples:
        for game in s["instances"]:
            start=game.get("started",s["at"]-1);end=s["at"]+1
            if intervals and start<=intervals[-1][1]:intervals[-1][1]=max(intervals[-1][1],end)
            else:intervals.append([start,end])
    overlap=[]
    for p in (HERE/"scope-rehearsal").glob("*/*.json"):
        r=json.loads(p.read_text(encoding="utf8"));a=r["started_at"];b=a+r["seconds"]
        if any(c<=b and d>=a for c,d in intervals):overlap.append({"arm":r["arm"],"case":r["id"]})
    return {"monitor_started":samples[0]["at"],"last_sample":samples[-1]["at"],"samples":len(samples),
            "game_presence_samples":sum(bool(s["instances"]) for s in samples),"overlapping_replays":overlap,
            "coverage":"Process presence was sampled after the user asked about playing. Primary project and 128K runs were already finished."}
if __name__=="__main__":
    import sys
    if sys.argv[1:]==["audit"]:
        stats=audit();put(OUT/"replay-game-check.json",stats);print(json.dumps(stats))
    else:watch()
