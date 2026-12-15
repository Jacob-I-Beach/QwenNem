"""Create blinded grading packets as each period completes and publish a numerical progress heartbeat."""
import time
from common import HERE,LAB,get,put
from panel import pack

plan=get(HERE/"lock.json")
while True:
    runs={f.stem:get(f) for f in (HERE/"runs").glob("t*.json")}
    for wave in range(1,5):
        jobs=[j["trial"] for j in plan["order"] if j["period"]==wave]
        if all(j in runs for j in jobs) and not (HERE/"grading"/f"wave-{wave}.json").exists():
            pack(wave)
    ends=[r for r in runs.values() if r["end_turn_in_time"]]
    progress={"count":len(runs),"on_time":len(ends),"updated":time.time(),
              "assigned_seconds_in_finished_slots":len(runs)*90,
              "elapsed_seconds_in_finished_slots":round(sum(r["elapsed_s"] for r in runs.values()),1)}
    put(LAB/"progress.json",progress)
    if len(runs)==len(plan["order"]):break
    time.sleep(4)
