"""Repeat the unexpected B/C content difference on the same second 128K packet."""
import argparse
import gzip
from pathlib import Path
import experiment as exp
from experiment import HERE,OUT,RUNS,PUBLIC,LAB,PACKETS,read,write,stamp,get,post,sha,production_warm,engine,request,set_slots
from packets import SPEED
from semantic_score import semantic_grade
import run_public

SEED=39463
def freeze():
    path=OUT/"memory-repeat-protocol.json"
    if path.exists():raise FileExistsError(path)
    conditions={}
    for arm in ("B","C"):
        previous=read(RUNS/f"{SEED}-{arm}"/"result.json")
        record=next(v for v in previous["samples"] if v["workload"]=="long")
        conditions[arm]={"slots":previous["actual"]["expert_slots"],"original_answer_sha256":sha(record["answer"].encode())}
    write(path,{"frozen_utc":stamp(),"seed":SEED,"order":["B","C"],"conditions":conditions,"script_sha256":sha(Path(__file__).read_bytes()),
                "question":"Does the unexpected loss of two content-correct titles repeat on the identical long packet at the same expert placement?",
                "design":"Fresh engine for each condition. Match the original observed slot counts as closely as the backend permits. Replay the exact earlier fixed-decode and compact-control requests in their original within-condition order. Erase the slot before each request. Reverse the order of B/C across configurations relative to the first observation of this ledger. Use the previously fixed content scorer and reveal both generations.",
                "interpretation":"A repeated B advantage on this same packet supports within-packet reproducibility, not independent generalization. If C recovers, report the original regression as unstable. Make no claim about a CPU/GPU arithmetic mechanism without a numerical trace."})
def run():
    protocol=read(OUT/"memory-repeat-protocol.json");assert protocol["script_sha256"]==sha(Path(__file__).read_bytes())
    run_public.BASE=LAB;exp.LAB=LAB
    orig=read(OUT/"protocol.json");gold=read(PACKETS/f"{SEED}-key.json")
    results=[]
    assert get(PUBLIC,"/health").get("waiting",0)==0
    try:
        assert post(PUBLIC,"/api/unload",{},180)["success"]
        for arm in protocol["order"]:
            folder=HERE/"memory-repeats"/arm
            if (folder/"result.json").exists():results.append(read(folder/"result.json"));continue
            expected=protocol["conditions"][arm]["slots"]
            with engine("q4",folder) as layout:
                state,_,ok=set_slots(expected);assert ok
                trace=[state["expert_slots"]]
                for _ in range(12):
                    delta=state["expert_slots"]-expected
                    if not delta:break
                    reserve=max(0,round(state["reserve_mib"]+delta*state["expert_cache_full_mib"]/state["expert_slots_full"]))
                    state=post(LAB,"/v1/vram",{"reserve_mib":reserve},60);trace.append(state["expert_slots"])
                assert abs(state["expert_slots"]-expected)<=max(16,round(expected*.02))
                samples=[]
                for key in reversed(SPEED):samples.append(request(folder,key,SPEED[key],False,144,0))
                for task in ("short","long"):
                    text=gzip.decompress((PACKETS/f"{SEED}-{task}.txt.gz").read_bytes()).decode()
                    assert sha(text.encode())==orig["packet_hashes"][str(SEED)][task]
                    r=request(folder,task,text,True,2304,1408,gold)
                    r["semantic"]=semantic_grade(r["answer"],gold);samples.append(r)
                long=samples[-1]
                row={"arm":arm,"expected_slots":expected,"actual_slots":state["expert_slots"],"slot_attempts":trace,"allocation":layout,
                     "samples":samples,"long_semantic":long["semantic"],"same_final_bytes":sha(long["answer"].encode())==protocol["conditions"][arm]["original_answer_sha256"]}
                write(folder/"result.json",row);results.append(row)
        write(OUT/"memory-repeat-results.json",{"seed":SEED,"runs":results,"completed_utc":stamp()})
    finally:
        write(OUT/"final-local-service.json",production_warm())
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--freeze",action="store_true")
    if parser.parse_args().freeze:freeze()
    else:run()
