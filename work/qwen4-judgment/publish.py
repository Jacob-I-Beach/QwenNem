"""Publish public answers, independent grades and bounded operational receipts."""
import json
from pathlib import Path
import re
from stop_trial import grade
from native_trial import CASES, FILES, best

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/"outputs/Qwen4-evaluation"
def load(p):return json.loads((HERE/p).read_text(encoding="utf8"))
def save(p,obj):(OUT/p).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf8")

direct=load("stop-trial.json")
lookup={a:d for a,b,c,d in direct["protocol"]["cases"]}
for r in direct["runs"]:
    value=r["answer"]
    match=re.search(r"\x60\x60\x60(?:json)?\s*(.*?)\x60\x60\x60",value,re.S)
    r["substantive_correct"]=grade(r["id"],match.group(1).strip() if match else value,lookup[r["id"]])
    r["strict_correct"]=r.pop("correct")
cells={}
for arm in ("prior","candidate"):
    for group in ("easy","hard"):
        rows=[r for r in direct["runs"] if r["arm"]==arm and r["group"]==group]
        cells[f"{arm}_{group}"]={"count":len(rows),"substantive":sum(r["substantive_correct"] for r in rows),
                         "strict":sum(r["strict_correct"] for r in rows),"tokens":sum(r["completion_tokens"] for r in rows),
                         "seconds":round(sum(r["wall_s"] for r in rows),2),
                         "deliberation_words":sum(r["deliberation"]["words"] for r in rows),
                         "repeated_sixgrams":sum(r["deliberation"]["repeated_sixgrams"] for r in rows),
                         "revision_markers":sum(r["deliberation"]["revision_markers"] for r in rows)}
direct["aggregate"]=cells
save("stopping-direct.json",direct)

cases={"spec":"finish","mention":"finish","scope":"finish","trap":"finish","optimization":"finish",
       "bytes":"shipped","digest":"shipped","python_version":"transfer","app_referent":"transfer"}
entries=[]
additional=[(k,"catalog") for k in ("spec","scope","mention")]+[(k,arm) for arm in ("confirmed","replay") for k in ("bytes","digest")]
for key,arm in [*cases.items(),*((k,"checkonly") for k in ("bytes","digest","trap","optimization")),*additional]:
    x=load(f"native-{arm}-{key}.json")
    x["completed_generation_calls_with_usage"]=sum(isinstance(t,int) for t in x["completion_tokens"])
    # The local runtime can also open background requests that disconnect with no
    # streamed usage. Do not assign those extra calls a foreground cost or purpose.
    x.pop("primary_rounds",None);x.pop("recorded_assistant_steps",None)
    if arm=="confirmed":
        # The separate replay audit below inspects the Web Shell's native event envelopes.
        x.pop("reloaded_visible_answer",None);x.pop("reload_shape",None)
    x["strict_grade"]=x.pop("passed")
    if key=="digest":
        x["substantive_grade"]=x["answer"].strip().strip("\x60") in x["proofs"]
    elif key=="spec":x["substantive_grade"]=x["strict_grade"] and x["primary_cited"]
    else:x["substantive_grade"]=x["strict_grade"]
    entries.append(x)
save("stopping-desktop.json",{"system":"Regular qwen4-local on the RTX 4060 through the Desktop Web Shell session API; new throwaway standalone projects and isolated profiles. Public-source searches use the network. Model calls go to loopback only.",
     "tasks":CASES,"synthetic_workspace_utf8_lf":FILES,"optimization_expected":best(),
     "reference_setting_turn":"I'm testing the Qwen Code Desktop app on Windows, specifically its standalone chat list. Our support guide says a background process may hold a chat folder open. Please just acknowledge.",
     "settings":"Same High effort, greedy temperature, seed 324877, same tools. For the paired receipt trials, only the hook that returns the verified answer was switched off in checkonly. Wall time includes daemon prompt execution; neither app startup nor project creation is charged. Single observation per cell; uncontrolled Windows scheduling and prompt cache.",
     "notes":"For the byte count and digest, the promoted outcome requires the answer to be a persisted assistant message. An initial build emitted a transient stop notice and failed that criterion on both. The full catalog repeats used the normal native tool choices, a temporary notes directory, registered-check and image schemas backed by inert fixtures, and permission for the intended synthetic file edit. The other five original job types did not use the direct file finish. The two transfer scenarios are independent new projects. The confirmed runs exercised the final multi-result and active-goal guards.",
     "runs":entries})
deletes={}
for k,file in (("original","delete-before.json"),("fixed","delete-receipt.json")):
    deletes[k]={}
    for case,(http,payload) in load(file).items():
        deletes[k][case]={"http":http,**{v:len(payload[v]) for v in ["removed","notFound","archived","fileCleanupPending"] if v in payload},
                         "errors":[{"code":e["code"],"message":e["message"]} for e in payload.get("errors",[])]}
save("standalone-delete-check.json",{"fixture":"Fresh native daemon confined to its own registered conversation root. All three IDs generated inside the fixture. The Windows lock is a separate process holding the test chat as its working directory. The sibling fixture stayed intact. No personal conversations were opened or deleted.",
     "pre_fix_os_error":{"code":"EBUSY","syscall":"rename"},"results":deletes})
print(json.dumps(cells,indent=1))
