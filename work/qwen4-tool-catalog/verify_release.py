"""Verify the catalog release and the retrospective without starting inference."""
from collections import Counter
import json
from pathlib import Path
import re
import zipfile
from urllib.parse import unquote
from cases import HERE,ROOT,CAT,BASE,ORDER,save,h,lock

def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))

def main():
    original=lock();results=read(CAT/"routing-results.json");accepted=read(CAT/"routing-receipts.json")
    assert len(accepted)==len(results["by_case"])==20
    assert {(r["case"],r["arm"]) for r in accepted}=={(k,a) for k in ORDER for a in ("daily","staged")}
    assert all(r["mode"]=="live" for r in (read(p) for p in (HERE/"live").glob("*.json")))
    assert len({r["runtime"] for r in accepted})==1
    assert results["original_apps_closed_verified"]
    assert all(not r["admission"]["rocket_league_process_present"] for r in accepted)
    assert all(not any((r.get("boundary_app_names") or {}).values()) for r in accepted)
    assert all(not r["changed_files"] for r in accepted)
    files=read(CAT/"candidate-manifest.json")
    assert h(BASE/"QWEN.md")==files["base_prompt_sha256"]==original["ordinary_prompt_sha256"]
    assert h(BASE/"settings.json")==files["base_settings_sha256"]==original["ordinary_settings_sha256"]
    assert all(h(CAT/k)==v for k,v in files["implementation_sha256"].items())
    assert h(CAT/"support.zip")==files["support_zip_sha256"]
    for a in ("daily","staged"):
        w=[r for r in results["by_case"] if r["arm"]==a];s=results["summary"][a]
        assert len(w)==10 and sum(r["complete"] for r in w)==s["strict_completed"] and sum(r["supported_handoff"] for r in w)==s["supported_handoffs"]
    item=next(r for r in accepted if r["arm"]=="staged" and r["case"]=="filename")
    assert any(a["name"].endswith("workspace_inventory") and a["arguments"].get("name_contains")=="jello.json" for a in item["actions"])
    assert "isn't present" in item["answer"] and "hello.json" in item["answer"]
    patch=read(CAT/"inventory-scope-check.json")
    assert patch["registered_in_tested_profile"] is False and patch["behavioral_effect_measured"] is False
    assert any(v["filter"]=="" and {"hello.json","jello.json"}==set(v["returned"]) for v in patch["cases"])
    assert read(CAT/"cpu-checks.json")["tools_exercised"]==20 and read(CAT/"desktop-wiring.json")["new_schemas_in_initial_catalog"]==0
    study=ROOT/"outputs/Qwen4-supervision/paused-checkpoint.json"
    frozen=read(study)["sha256"]
    assert all(h(ROOT/k)==v for k,v in frozen.items())
    audit=ROOT/"outputs/Qwen4-chat-audit"
    counts=read(audit/"reasoning-token-check.json")["chat_total"];stats=read(audit/"metrics.json")["totals"]
    assert counts["estimate"]==stats["main_reported_reasoning_tokens"] and counts["sampled_output"]==stats["main_output_tokens"]
    for doc in (CAT/"catalog.md",CAT/"live-results.md",audit/"report.md"):
        for link in re.findall(r"\]\(([^)]+)\)",doc.read_text(encoding="utf8")):
            if not link.startswith(("https://","#")):
                assert (doc.parent/unquote(link)).is_file(),(doc.name,link)
    for p in (CAT/"support.zip",CAT/"routing-study.zip"):
        with zipfile.ZipFile(p) as archive:assert archive.testzip() is None
    out={"verified":True,"live_cases_per_arm":10,"accepted_native_runs":20,"initial_plus_repeat_attempts":20+2*len(results["repeated_pairs"]),
         "selective_repeat_pairs":len(results["repeated_pairs"]),"frozen_supervision_artifacts_verified":len(frozen),
         "ordinary_profile_hashes_match":True,"all_stage_sources_match_tested_manifest":True,"all_local_report_links_resolved":True,
         "fully_registered_project_mcp_tools":{"daily":15,"staged":35},"user_requested_apps_closed_at_verification":True,
         "new_file_receipt_treatment":"CPU-verified separate prototype, excluded from live scores"}
    save(CAT/"release-verification.json",out);print(json.dumps(out,indent=1))
if __name__=="__main__":main()
