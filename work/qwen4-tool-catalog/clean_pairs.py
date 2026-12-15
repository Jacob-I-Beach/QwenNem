"""Repeat both sides of pairs affected by the user-requested app closure.

Original receipts are retained. Selection uses only timings / process presence.
"""
from http.server import ThreadingHTTPServer
import json
import threading
import time
import psutil
from cases import HERE,CAT,CASES,ORDER,lock,save
from native_test import QuietServer,Proxy,one

def game_apps():
    names={"rocketleague.exe","discord.exe","discordptb.exe","discordcanary.exe"}
    return sorted({v.info["name"] for v in psutil.process_iter(["name"]) if (v.info["name"] or "").casefold() in names})

def main():
    lock()
    cutoff=json.loads((HERE/"app-close-verified.json").read_text(encoding="utf8"))["both_apps_closed_verified_at"]
    affected=[];evidence=[]
    for key in ORDER:
        sides=[]
        for arm in ("daily","staged"):
            p=HERE/"live"/(arm+"-"+key+".json");r=json.loads(p.read_text(encoding="utf8"))
            # Write time includes shutdown/serialization. Require an additional 30 s margin before treating a start as post-close.
            near=p.stat().st_mtime-r["seconds"]-30<=cutoff
            sides.append(bool(r["admission"]["rocket_league_process_present"] or near))
        if any(sides):affected.append(key)
        evidence.append({"case":key,"repeat_both":any(sides),"per_arm_timing_or_presence_flag":sides})
    save(HERE/"repeat-design.json",{"selected":affected,"reviewed_outcomes_for_selection":False,"reason":"App-close boundary; both arms are repeated if either side overlaps or the lower-bound start falls within 30 seconds of the verified closure.","cases":evidence})
    g=QuietServer(("127.0.0.1",0),Proxy);g.mode="live";g.live_authorized=True;threading.Thread(target=g.serve_forever,daemon=True).start()
    dest=HERE/"clean";dest.mkdir(exist_ok=True)
    try:
        for key in affected:
            i=ORDER.index(key)
            for arm in (("daily","staged") if i%2==0 else ("staged","daily")):
                p=dest/(arm+"-"+key+".json")
                if p.is_file():continue
                before=game_apps()
                result=one(g,arm,key,CASES[key]["prompt"])
                result["boundary_app_names"]={"before":before,"after":game_apps()};save(p,result)
                print("Post-close pair",arm,key,result["seconds"],flush=True)
    finally:g.shutdown();g.server_close()
    print("GPU_REQUESTS_FINISHED",flush=True)
if __name__=="__main__":main()
