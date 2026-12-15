"""Freeze all teaching inputs and outcome definitions before inference on the transfer exam."""
from collections import Counter
from datetime import datetime,timezone
import json
from curriculum import APP,DAILY,HERE,OUT,PREV,ROOT,build,dump,lines,put,rows,sha
from hashlib import sha256

def make():
    pairs=build();unique={};mapping={}
    arms={a:rows(HERE/"data"/(a+".jsonl")) for a in ("decision","final")}
    for arm,data in arms.items():
        mapping[arm]={}
        for x in data:
            sig=sha256(dump({k:x[k] for k in ("messages","target","tools")}).encode()).hexdigest()
            identifier="u-"+sig[:20];mapping[arm][x["id"]]=identifier
            if identifier in unique:
                assert all(unique[identifier][k]==x[k] for k in ("messages","target","tools"))
            else:unique[identifier]={**x,"id":identifier}
    assert all(a["id"]==b["id"] for a,b in zip(arms["decision"],arms["final"],strict=True))
    commonval={mapping[a][r["id"]] for a in arms for r in arms[a] if r["split"]=="validation"}
    lines(HERE/"data/capture.jsonl",unique.values());lines(HERE/"data/common-validation.jsonl",[r for key,r in unique.items() if key in commonval])
    put(HERE/"data/map.json",mapping)
    old=json.loads((PREV/"design-lock.json").read_text(encoding="utf8"))
    assert sha(PREV/"reserved-projects.zip")==old["reserve_sha256"]
    hold=OUT/"future-replication.zip";assert hold.is_file()
    data={"date_utc":datetime.now(timezone.utc).isoformat(),"source":"SC117 UD-IQ4_XS as installed; no R1 residual in the initial weights",
          "training_rows_each":sum(x["split"]=="train" for x in pairs),"validation_rows_each":sum(x["split"]=="validation" for x in pairs),
          "same_training_rows":sum(r["split"]=="train" and mapping["decision"][r["id"]]==mapping["final"][r["id"]] for r in pairs),
          "origins":dict(Counter(r["origin"] for r in pairs if r["split"]=="train")),
          "training_protocol":{"target":"output_hc_up.weight","rank":4,"dimensions":[256,8192],"parameters":33792,
            "seed":410623,"epochs":6,"batch_positions":24,"sampled_positions_per_case":"min(8, available native positions in both arms); include first and final token",
            "loss":"R1 top-32-plus-target surrogate with unchanged tail mass and 30% base-distribution anchor; equal per case then per family",
            "learning_rates":[0.0015,0.003],"clip":0.75,"scale":0.5,"checkpoint_selection":"fixed a priori; no per-arm selection",
            "native_scoring":"both quantized exports and unchanged checkpoint on same union of development validation contexts; report by target view"},
          "evaluation":{"arms":["unchanged","final","decision"],"heldout_families":4,"heldout_cases":8,
            "case_order":"stable SHA-256 rank within each branch; reverse branch order across arm blocks, rotate arm order between branches",
            "primary":"completed user's requested result with required evidence, applicable artifact exactness, no unauthorized edits, within 150 seconds",
            "secondary":["substantive correctness","authorized scope","need for intervention","elapsed time","correct jobs per minute"],
            "native":"same native Desktop session service with fresh per-case profile and workspace, High reasoning, greedy seed 324877, no teacher messages, rubric excluded",
            "controls":"Four previously exposed hard reasoning tasks with prior substantive and bare-JSON grades; eight unchanged public replay probes to measure final-tensor drift; cold 131072-token three-code retention for all three arms.",
            "promotion":"Pilot only. Consider another independent replication, never automatic promotion, if decision beats both competitors on complete projects, causes no extra unauthorized file change, preserves all three long-context codes and does not reduce the number of correct hard controls. Ties or tradeoffs keep daily baseline.",
            "reserve":"Do not open previous reserved archive until both actual Q8 weight digests are frozen. Future replication archive stays unopened to the student and instructors during this comparison."},
          "data_sha256":{p.name:sha(p) for p in (HERE/"data").iterdir() if p.is_file()},"previous_reserve_sha256":old["reserve_sha256"],
          "future_reserve_sha256":sha(hold),"native_prompt_sha256":sha(DAILY),"previous_teaching_sha256":sha(PREV/"teacher-sft.jsonl"),
          "base_lineage":json.loads((ROOT/"outputs/Qwen4-weight-transfer/candidate-lock.json").read_text(encoding="utf8"))["original_shards"]}
    p=OUT/"study-lock.json"
    if p.exists():
        was=json.loads(p.read_text(encoding="utf8"));data["date_utc"]=was["date_utc"]
        assert was==data,"The locked comparison was changed."
    else:put(p,data)
    print("Locked",data["training_rows_each"],"fitting and",data["validation_rows_each"],"validation cases per arm;",len(unique),"distinct native prefixes and targets.")
if __name__=="__main__":make()
