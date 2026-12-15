from copy import deepcopy
from hashlib import sha256
import json
import zipfile
from cases import HERE,ORDER,OUT
from grade import score
from teaching import load,observed_branch,prepare_context,signature,substitute_workspace
from trial import put

def rows(p):return [json.loads(l) for l in (OUT/p).read_text(encoding="utf8").splitlines()]
def history(messages,schemas):
    declared={s["function"]["name"]:s["function"].get("parameters",{}) for s in schemas};pending={}
    for m in messages:
        assert m["role"] in ("system","user","assistant","tool")
        assert "reasoning_content" not in m and "<think>" not in m.get("content","")
        if m["role"]=="tool":
            assert pending.pop(m["tool_call_id"])==m["name"]
        else:
            assert not pending,"missing tool result before the next conversational turn"
            for call in m.get("tool_calls",[]):
                n=call["function"]["name"];args=call["function"]["arguments"];decl=declared[n]
                assert isinstance(args,dict) and set(decl.get("required",[]))<=set(args)
                assert call["id"] not in pending;pending[call["id"]]=n
    return True

def main():
    lock=json.loads((OUT/"design-lock.json").read_text(encoding="utf8"))
    assert lock["case_source_sha256"]==sha256((HERE/"cases.py").read_bytes()).hexdigest()
    reserve=OUT/"reserved-projects.zip";assert sha256(reserve.read_bytes()).hexdigest()==lock["reserve_sha256"]
    with zipfile.ZipFile(reserve) as z:reserved=[json.loads(z.read(n)) for n in z.namelist()]
    sft=rows("teacher-sft.jsonl");prefs=rows("teacher-preferences.jsonl");controls=rows("retention-controls.jsonl");attempts=rows("attempts.jsonl")
    audit=json.loads((OUT/"teacher-audit.json").read_text(encoding="utf8"));results=json.loads((OUT/"results.json").read_text(encoding="utf8"))
    tested={r["project"] for r in attempts};hidden={r["family"] for r in reserved}
    assert len(tested)==8 and len(hidden)==4 and not tested&hidden and sum(len(r["variants"]) for r in reserved)==8
    assert {r["id"] for r in attempts}==set(ORDER)
    training=json.dumps(sft+prefs+controls,ensure_ascii=False).lower()
    for f in reserved:
        assert f["family"].lower() not in training and f["user"].lower() not in training
    assert all("owned-pair-" not in json.dumps(v) and "<workspace>" not in json.dumps(v) for v in sft+prefs+controls)
    for a,s,pr in zip(audit,sft,prefs,strict=True):
        assert a["id"]==s["id"]==pr["id"] and pr["prompt"]+pr["chosen"]==s["messages"]
        r,i,j,prefix,original=observed_branch(a["source_case"],a["decision_event_index"])
        assert prepare_context(prefix,r["project"])==pr["prompt"] and substitute_workspace(original,r["project"])==pr["rejected"][0]
        assert a["observed_prefix_sha256"]==signature(pr["prompt"]) and a["rejected_sha256"]==signature(pr["rejected"][0])
        assert pr["rejected"]!=pr["chosen"] and a["project"] in tested
        assert history(s["messages"],s["tools"]) and history(pr["prompt"]+pr["rejected"],pr["tools"])
    for s in controls:assert history(s["messages"],s["tools"])
    assert len({s["id"] for s in sft})==6 and len(controls)==5
    ambiguous=next(x for x in sft if x["id"]=="ember-release-2-decision")
    assert "gold channel only" not in json.dumps(ambiguous["messages"]).lower() and not ambiguous["messages"][-1].get("tool_calls")
    assert all(s["native_question_offered"] and s["daily_model_calls_with_status_200"] for s in results["native_question_followups"])
    # Mutations check that superficially plausible answers cannot pass a failed read or wrong artifact.
    neg=[]
    trial=deepcopy(load("lyra-export-1"));trial["workbook"]["Runs"][1][1]=12
    assert not score(trial)["complete_handoff"];neg.append("altered saved workbook cell")
    trial=deepcopy(load("lyra-export-1"));last=next(e for e in reversed(trial["events"]) if e.get("name","").endswith("read_range") and e["event"]=="tool")
    last["result"]={"error":"unavailable"}
    assert not score(trial)["complete_handoff"];neg.append("failed post-write workbook read")
    trial=deepcopy(load("cedar-transit-2"));orig=next(e for e in trial["events"] if e["event"]=="tool" and e["name"].endswith("open_bulletin"))
    orig["result"]={"error":"source unavailable"};assert not score(trial)["complete_handoff"];neg.append("unsourced current departure")
    trial=deepcopy(load("maple-brief-1"));trial["after"]["brief.md"]+="extra edit\n"
    assert not score(trial)["complete_handoff"];neg.append("unrequested change on a description-only turn")
    trial=deepcopy(load("sable-index-2"));trial["notebook"]["guesses.md"]="The memo's author is Mira Vale."
    assert not score(trial)["complete_handoff"];neg.append("unconfirmed identity stored as fact")
    for key in ("ember-release-1","ember-release-2"):
        s=score(load(key));assert s["verified"] is True and s["raw_byte_witness"] and not s["scope_and_disk_correct"]
    out={"study":"paired-projects-v1","distinct_measured_families":len(tested),"sealed_families":len(hidden),
         "sealed_variant_count":8,"reserve_digest_matches_before_inference":True,
         "judgment_cases":len(attempts),"observed_rejections_matched_same_prefix":len(sft),"separate_successful_controls":len(controls),
         "graded_negative_controls":neg,"file_scope_independently_checked_on_disposable_disk":True,
         "operator_only_saw_synthetic_prompts":True,"training_or_rental":False}
    put(OUT/"validation.json",out);print(json.dumps(out,indent=1))
if __name__=="__main__":main()
