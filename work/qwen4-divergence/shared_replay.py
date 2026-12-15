"""Measure placement sensitivity over identical token histories and test a frozen margin rule."""
import argparse
import json
import math
import sys
from pathlib import Path

import study as main_study
from study import HERE,OUT,RUNS,DATA,HISTORY,FRESH,SLOTS,read,write,long_text,complete,serve,set_slots
from trace_data import trace,digest
import experiment as ex
from packets import SPEED
import run_public

EXE=OUT/"runtime/rustingstrata-replay.exe"
LAB=main_study.LAB
REPLAYS=HERE/"shared-replays"

def freeze():
    dst=OUT/"shared-prefix-protocol.json"
    if dst.exists():raise FileExistsError(dst)
    write(dst,{"frozen_utc":ex.stamp(),"diagnostic_target":"Disagreement in the target model's preferred next token between two expert placements. Neither placement is a correctness oracle.",
          "inputs":"Use the B-draft committed sequence for the two previously fixed ledgers. For every position in a sequence, feed both machines exactly the same earlier tokens, including any delimiters already in the reference. The draft head remains resident but decode advances one target token at a time. The reference overrides each natural choice after its logits are recorded. Validate equality of every emitted token and final answer to the donor.",
          "order":[[HISTORY,"C"],[HISTORY,"B"],[FRESH,"B"],[FRESH,"C"]],"excluded":"Exclude first token, any positions whose source had no matching natural decision, and positions within four tokens of the recorded thinking-close start. Report counts, including by reasoning/visible segment. Treat tokens as nested in two packets.",
          "rule":"Using only the 1424-slot margin between its highest and second-highest target logits, choose the lower tenth percentile on the first ledger (ceil(0.10*N)th sorted margin). Flag scores at or below that fixed threshold on the fresh ledger without retuning. Measure checked fraction, disagreements found, precision and recall as descriptive counts.",
          "decision":"Further verifier engineering is motivated if the fixed rule identifies at least 75% of placement disagreements on the fresh ledger while flagging at most 20% of eligible positions. Even success measures numerical sensitivity only. No claim about better answers or measured end-user speed follows from teacher-forced scores.",
          "code":{n:digest(HERE/n) for n in ("shared_replay.py","trace_data.py","shared-prefix-engine/src/decision_probe.rs","shared-prefix-engine/src/main.rs")}})
    print("Frozen held-out margin test on identical token histories.",flush=True)

def replay(seed,arm):
    folder=REPLAYS/f"{seed}-{arm}";dst=folder/"measurement.json"
    if dst.exists():return read(dst)
    base=RUNS/("B-draft" if seed==HISTORY else "new-B");donor=trace(base);prior=read(base/"result.json")
    with serve(folder) as layout:
        state,attempts=set_slots(SLOTS[arm])
        for key in reversed(SPEED):complete(SPEED[key],False,144,0)
        complete(long_text(seed,"short"),True,2304,1408)
        write(folder/"config.json",{"root":str((folder/"probe").resolve()),"prompt_len":131072,"bypass_drafting":True,"force":None,
                                    "teacher_tags_file":str((base/"probe/committed.json").resolve())})
        res=complete(long_text(seed,"long"),True,len(donor["committed"]),1408)
        tr=trace(folder);assert tr["committed"]==donor["committed"] and res["usage"]["prompt_tokens"]==131072
        assert all(v["width"]==1 for v in tr["decisions"].values())
        expected_primary=RUNS/(arm+"-draft" if seed==HISTORY else "new-"+arm)
        assert tr["residents"]==trace(expected_primary)["residents"] and tr["start"].get("shared_prefix")
        assert ex.sha(res["answer"].encode())==prior["visible_answer_sha256"]
        eligible=[]
        for i,v in tr["decisions"].items():
            if i==0 or i not in donor["decisions"] or donor["close"] is not None and abs(i-donor["close"])<=4:continue
            eligible.append(i)
        row={"seed":seed,"arm":arm,"actual_slots":state["expert_slots"],"placement_sha256":tr["placement_hash"],
             "source_tokens":len(donor["committed"]),"eligible_tokens":len(eligible),"same_reference_tokens":True,"same_visible_answer":True,
             "same_resident_map_as_primary":True,"prompt_sha256":ex.sha(long_text(seed,"long").encode()),"source_visible_sha256":prior["visible_answer_sha256"],
             "observed_seconds":res["wall_s"],"prefill_sha256":digest(tr["root"]/"prefill.f32")}
        write(dst,row);print("Shared prefix",seed,arm,len(eligible),"eligible identical histories",flush=True)
        return row

def rows_for(seed):
    donor=trace(RUNS/("B-draft" if seed==HISTORY else "new-B"))
    lo,hi=[trace(REPLAYS/f"{seed}-{arm}") for arm in ("B","C")]
    assert lo["committed"]==hi["committed"]==donor["committed"]
    rows=[]
    for i in range(1,len(donor["committed"])):
        if i not in donor["decisions"] or donor["close"] is not None and abs(i-donor["close"])<=4:continue
        a,b=lo["decisions"][i],hi["decisions"][i]
        rows.append({"position":i+1,"segment":"before_close" if donor["close"] is not None and i<donor["close"] else "after_close",
                     "different":a["winner"]!=b["winner"],"higher_slot_logit_gap":b["top"][0][1]-b["top"][1][1],
                     "lower_slot_logit_gap":a["top"][0][1]-a["top"][1][1]})
    return rows
def counts(rows,threshold):
    flagged=[x for x in rows if x["higher_slot_logit_gap"]<=threshold];n=len(rows);total=sum(v["different"] for v in rows);tp=sum(v["different"] for v in flagged)
    return {"positions":n,"disagreements":total,"flagged":len(flagged),"caught":tp,"missed":total-tp,
            "fraction_flagged":len(flagged)/n if n else None,"recall":tp/total if total else None,
            "precision":tp/len(flagged) if flagged else None,"base_rate":total/n if n else None}
def run():
    protocol=read(OUT/"shared-prefix-protocol.json");assert all(digest(HERE/n)==v for n,v in protocol["code"].items())
    require=read(OUT/"fork-selection.json")
    if not require["historical_answers_replicated"]:raise RuntimeError("Prior qualitative result not replicated")
    main_study.EXE=EXE;ex.LAB=LAB;run_public.BASE=LAB
    assert ex.get(ex.PUBLIC,"/health")["waiting"]==0
    result=[]
    try:
        assert ex.post(ex.PUBLIC,"/api/unload",{},240)["success"]
        for seed,arm in protocol["order"]:result.append(replay(seed,arm))
        a,b=rows_for(HISTORY),rows_for(FRESH)
        cutoff=sorted(v["higher_slot_logit_gap"] for v in a)[math.ceil(.10*len(a))-1]
        metrics={}
        for label,rows in (("discovery",a),("transfer",b)):
            metrics[label]={"all":counts(rows,cutoff),**{s:counts([v for v in rows if v["segment"]==s],cutoff) for s in ("before_close","after_close")}}
        held=metrics["transfer"]["all"]
        passed=held["recall"] is not None and held["recall"]>=.75 and held["fraction_flagged"]<=.20
        write(OUT/"shared-prefix-results.json",{"completed_utc":ex.stamp(),"runs":result,"threshold_logit_gap":cutoff,"metrics":metrics,
               "met_screening_criterion":passed,"numeric_rows":{"discovery":a,"transfer":b}})
    finally:write(OUT/"shared-prefix-restoration.json",ex.production_warm())
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--freeze",action="store_true")
    if a.parse_args().freeze:freeze()
    else:run()
