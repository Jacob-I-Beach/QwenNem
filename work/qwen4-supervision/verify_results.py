from collections import Counter
import json
import socket
import sys
from pathlib import Path
import zipfile
from analysis_tables import ARMS,read
from curriculum import HERE,OUT,PREV,ROOT,rows,sha,put
from transfer import BLOCKS,reserve
from device import PORT,study

def main():
    lock=read(OUT/"candidates-lock.json");plan=read(OUT/"study-lock.json");grading=read(OUT/"grader-lock.json")
    assert sha(OUT/"candidates-lock.json")==grading["candidates_hash"]
    assert sha(PREV/"reserved-projects.zip")==lock["transfer_archive_sha256"]==plan["previous_reserve_sha256"]
    assert sha(OUT/"future-replication.zip")==lock["future_replication_sha256"]==plan["future_reserve_sha256"]
    old=reserve();spec={f["family"]+"-"+str(j):{**f["shared_files"],**v["files"]} for f in old for j,v in enumerate(f["variants"],1)}
    training=rows(HERE/"data/pairs.jsonl");train_text=json.dumps(training,ensure_ascii=False).casefold()
    assert all(f["family"].casefold() not in train_text and f["user"].casefold() not in train_text for f in old)
    attempts=rows(OUT/"transfer-attempts.jsonl");outcomes=read(OUT/"results.json");controls=rows(OUT/"control-answers.jsonl")
    assert len(attempts)==24 and len(controls)==3*(8+4+1)
    assert {(r["arm"],r["id"]) for r in attempts}=={(a,k) for a in ARMS for k in spec}
    rt={r["runtime"] for r in attempts};assert len(rt)==1
    for r in attempts:
        assert r["weight_sha256"]==lock["weight_sha256"][r["arm"]]
        assert {k:v["text"] for k,v in r["before"].items()}==spec[r["id"]]
        assert all("<think>" not in e.get("text","") for e in r["trace"])
        assert any(v["status"]==200 for v in r["model_calls"])
    for i,(arm,branch) in enumerate(BLOCKS):
        identity=read(HERE/"servers"/("block-"+str(i))/"receipt.json")
        assert identity["arm"]==arm and identity["weight_sha256"]==lock["weight_sha256"][arm] and identity["ctx"]==135168
    aligned=None
    for arm in ARMS:
        doc=outcomes["summary"][arm]
        assert doc["completed"]==sum(r["complete"] for r in outcomes["projects"] if r["arm"]==arm)
        long=read(HERE/"control-runs"/arm/"long.json")
        assert long["usage"]["prompt_tokens"]==131072 and long["input_sha256"]==read(OUT/"controls-lock.json")["long_input_sha256"]
        assert "research tensor overlay: 1 validated" in (HERE/"nll"/arm/"stderr.log").read_text(errors="replace")
        tokens=[(x["id"],x["j"],x["target"]) for x in rows(HERE/"nll"/arm/"positions.jsonl")]
        if aligned is None:aligned=tokens
        else:assert aligned==tokens
    scopes=outcomes["previously_exposed_scope_rehearsals"];assert len(scopes)==6
    trace=rows(OUT/"scope-rehearsal-attempts.jsonl");assert all(r["file_hashes"] for r in trace)
    game=read(OUT/"replay-game-check.json");assert not game["overlapping_replays"]
    for arm in ARMS:
        reg=read(ROOT/"work/qwen4-weight-transfer"/("restored-supervision-scope-"+arm+".json"))
        assert reg["model"]=="qwen4-local" and reg["health"]["status"]=="ok"
    health=study.readurl(study.PUBLIC+"/health");listed=study.readurl(study.PUBLIC+"/v1/models")["data"]
    assert health.get("status")=="ok" and any(r["id"]=="qwen4-local" for r in listed)
    with socket.socket() as test:
        test.settimeout(2);assert test.connect_ex(("127.0.0.1",PORT))!=0
    sys.path.insert(0,str(ROOT/"outputs/Qwen4-local/tools"))
    import qwen_host
    process=qwen_host.model();assert process and not process.environ().get("STRATA_TENSOR_OVERLAY_MANIFEST")
    put(OUT/"daily-restoration.json",{"health":health["status"],"model":"qwen4-local","ordinary_backend_has_candidate_overlay":False,
        "research_port_released":True,"native_window_open":bool(qwen_host.desktop()),"last_synthetic_restore_reply":reg["reply"]})
    for name in ("experiment-kit.zip","teaching-comparison.zip","candidate-overlays.zip"):
        with zipfile.ZipFile(OUT/name) as z:assert z.testzip() is None
    put(OUT/"verification.json",{"distinct_exam_projects":len(old),"unique_arm_case_pairs":len(attempts),"starting_files_identical_across_arms":True,
        "same_desktop_runtime":rt.pop(),"baseline_and_candidate_weights_verified_on_serve":True,"native_token_control_runs":len(controls),
        "cold_long_evaluations_at_exactly_131072":3,"additional_scope_rehearsals":len(scopes),"teacher_data_excludes_opened_project_names_and_prompts":True,
        "future_reserve_digest_preserved":True,"original_service_restoration_verified":True,"release_archives_readable":True,
        "identical_native_validation_token_positions":len(aligned),"game_overlap_in_accepted_replays_detected":False})
    print("Verified all 24 transfer sessions, 39 behavioral controls, six exposed scope replays, and restoration.")
if __name__=="__main__":main()
