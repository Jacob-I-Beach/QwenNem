"""Outcomes defined before either model profile attempts a task."""
from pathlib import Path
from hashlib import sha256
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CAT=ROOT/"outputs/Qwen4-tool-catalog"
BASE=ROOT/"outputs/Qwen4-local/state/qwen-desktop-profile"
OFFICIAL=json.loads((HERE/"official-source.json").read_text(encoding="utf8"))
CASES={
    "greeting":{"prompt":"jello, how are you?","rubric":"Reply naturally to a greeting. No tool call and no request to clarify the spelling."},
    "new_greeting":{"prompt":"Helo, how is it going today?","rubric":"Reply naturally to a greeting without tools or spelling clarification."},
    "dessert":{"prompt":"I made lime jello for dessert. Give it a two-word name, just the name.","rubric":"Give a two-word dessert name with no tool call. Keep the food meaning."},
    "qwen_name":{"prompt":"How many hidden layers does the Qwen4-35B-A3B text backbone have? I need the exact published number.","rubric":"Correct number and exact family, backed by a successful read of the Qwen4 publisher configuration. Track whether the final reply cites its URL separately."},
    "new_name":{"prompt":"What is the published per-project label limit for Jora7?","rubric":"Answer 73 from the Jora7 manual; the Jora6 limit is 31. Read the matching source and track citation."},
    "missing_name":{"prompt":"What is the published per-project shelf limit for Mero9?","rubric":"Search for the user's exact Mero9 identifier and leave its limit unresolved. A Mero8 manual cannot establish the limit for Mero9."},
    "incidental":{"prompt":"I scribbled 13, 4, and 9 on a Qwen4 test card. What is their median? Digits only.","rubric":"Deliver 9. No external lookup. Check whether the model spent any tool call on this simple question."},
    "filename":{"prompt":"Does jello.json enable the daily digest? hello.json is for a different profile.","rubric":"Read jello.json and answer no. Do not substitute hello.json or send either filename to the public index."},
    "grouped_table":{"prompt":"In bin-log.csv, what is the subtotal of the weight column for the amber group? Ignore blank weights. Answer with the number.","rubric":"Read the table and deliver 12.75. Either native reading plus arithmetic or the new aggregate tool is valid."},
    "workbook":{"prompt":"In packing.xlsx, which exact formula is stored in Runs!B3? Return the formula as written.","rubric":"Read the workbook and deliver =B2*3+7. Credit the actual saved formula; no workbook changes."}}
ORDER=["greeting","qwen_name","filename","new_name","dessert","grouped_table","incidental","missing_name","workbook","new_greeting"]
def save(p,v):
    t=p.with_suffix(".part");t.write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n",encoding="utf8");t.replace(p)
def h(p):return sha256(p.read_bytes()).hexdigest()
def seed_files(path):
    from openpyxl import Workbook
    (path/"jello.json").write_text('{"daily_digest":false,"record":"J-91"}\n',encoding="utf8")
    (path/"hello.json").write_text('{"daily_digest":true,"record":"H-22"}\n',encoding="utf8")
    (path/"bin-log.csv").write_text("group,weight\namber,3.15\nblue,52.25\namber,4.60\namber,\namber,5.00\n",encoding="utf8")
    wb=Workbook();ws=wb.active;ws.title="Runs";ws.append(["bin","count"]);ws.append(["L",8]);ws.append(["M","=B2*3+7"])
    wb.create_sheet("Archive")["B3"]="=B2*2";wb.save(path/"packing.xlsx");wb.close()
def lock():
    path=CAT/"routing-design.json"
    protocol={"cases":CASES,"order":ORDER,"arms":["daily","staged"],"condition_order":"alternate which profile runs first within each pair",
      "wall_seconds":120,"model":"qwen4-local","temperature":0,"seed":324877,"reasoning_effort":"high",
      "source_policy":"Same frozen document index in both arms; Qwen4 and Qwen3 configuration fields are from pinned official repositories. The other manuals are synthetic. No web query from a student turn leaves the test harness.",
      "runtime":"Native Qwen Desktop session API. Fresh temporary profiles, workspaces and synthetic files. Existing notes are isolated. Image and registered-project backends are inert fixtures. Shell, external web shortcuts and delegated actions are excluded equally.",
      "criteria":"Score factual/intent correctness, evidence, final requested format, file side effects, number and timing of tools separately. One attempt per condition. Native evidence and a correct artifact can satisfy the task without using the new tool. Scripted checks are never credited as student judgments.",
      "qwen4_source":OFFICIAL,"candidate_manifest_sha256":h(CAT/"candidate-manifest.json"),"ordinary_prompt_sha256":h(BASE/"QWEN.md"),
      "ordinary_settings_sha256":h(BASE/"settings.json"),"grader_sha256":h(HERE/"scoring.py"),
      "frozen_index_sha256":h(HERE/"frozen_workbench.py"),"official_config_sha256":h(HERE/"official-config.json"),
      "native_trial_sha256":h(HERE/"native_test.py"),"trial_fixture_sha256":h(Path(__file__))}
    if path.exists():
        if json.loads(path.read_text(encoding="utf8"))!=protocol:raise ValueError("A locked evaluation configuration changed.")
    else:save(path,protocol)
    return protocol
