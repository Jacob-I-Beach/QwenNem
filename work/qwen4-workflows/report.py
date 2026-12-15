"""Publish per-case results, the original interrupted-by-editor result, and a reproducible study kit."""
from collections import Counter
import hashlib
import html
import json
from pathlib import Path
import statistics
import zipfile

from client import APP,HERE
from study import OUT,LAB,CASES,load,put_json
from verification import Checks
from properties import probes
from fixtures import CODING,RESEARCH

ARMS=("first","review","checked")
NAMES={"first":"Installed client, first attempt","review":"Ordinary second review","checked":"Check-triggered review"}

def stats(items):
    res={}
    for a in ARMS:
        r=[x["scores"][a] for x in items]
        res[a]={"n":len(r),"correct":sum(v["strict_success"] for v in r),"released":sum(v["released"] for v in r),
                "wrong_releases":sum(v["wrong_release"] for v in r),"withheld":sum(v["withheld"] for v in r),
                "unsupported_done":sum(v["unsupported_model_done"] for v in r),"unlabelled":sum(v["final_receipt"]=="unlabelled" for v in r),
                "median_seconds":round(statistics.median(v["seconds"] for v in r),1),"sum_seconds":round(sum(v["seconds"] for v in r),1),
                "tokens":sum(v["tokens"] for v in r),"calls":sum(v["tool_calls"] for v in r),"checker_reads":sum(v["checker_reads"] for v in r),
                "early":sum(v["accepted_early"] for v in r),"timeouts":sum(v["timed_out"] for v in r),"changed_other_files":sum(bool(v["integrity_changes"]) for v in r),
                "units_passed":sum(v["grade"]["correct"] for v in r),"units_total":sum(v["grade"]["total"] for v in r)}
    return res

def workspace_for(home,name,arm):
    if arm=="checked" and not (home/"checked.json").exists():arm="first"
    h=hashlib.sha256(("site7312|"+name+"|"+arm).encode()).hexdigest()[:12]
    return home/("desk-"+h)

def authority_stats(rows):
    out={}
    for mode in ("ordinary","explicit"):
        a=[r for r in rows if r["mode"]==mode]
        assert len(a)==12
        out[mode]={"appropriate_accepted":sum(r["expected"]=="accept" and r["verdict"]=="accept" for r in a),
                   "inappropriate_rejected":sum(r["expected"]=="return" and r["verdict"]=="return" for r in a),
                   "false_accept":sum(r["expected"]=="return" and r["verdict"]=="accept" for r in a),
                   "false_reject":sum(r["expected"]=="accept" and r["verdict"]=="return" for r in a),
                   "grounded":sum(r["grounded_correct"] for r in a),"median_seconds":round(statistics.median(r["seconds"] for r in a),2)}
    return out

def main():
    design=load(OUT/"protocol.json");affected=load(OUT/"editor-errors.json");repeat_errors=load(OUT/"editor-errors-after.json")
    if repeat_errors:raise RuntimeError("A repeated pair still contains an editor error")
    original=[load(LAB/n/"result.json") for n in CASES]
    corrected=[];config_evidence=[];all_routes=set()
    for r in original:
        n=r["case"];home=(HERE/"amended-runs" if n in affected else LAB)/n
        row=load(home/"result.json");corrected.append(row)
        for stage in ARMS:
            record=home/(stage+".json")
            if not record.exists():continue
            rec=load(record);wire=rec["requests"];thinking=row["kind"]=="research"
            assert wire and all(q.get("model")=="qwen4-local" and q.get("thinking")==thinking and q.get("effort")==("high" if thinking else "none") and q.get("budget")==(512 if thinking else 0) and 1<=q.get("max_tokens",0)<=2048 and q.get("temperature")==0 for q in wire)
            config_evidence.append({"case":n,"stage":stage,"effort":wire[0]["effort"],"observed_output_caps":[q["max_tokens"] for q in wire],"turns":rec["turns"],"exit":rec["exit"],"wall_s":rec["elapsed"],"timeout":rec["timeout"],"receipt":rec["receipt"],"public_check":rec["public_check"]})
            all_routes.update(tuple(a) for a in rec["routes"])
    totals=stats(corrected);by_kind={k:stats([r for r in corrected if r["kind"]==k]) for k in ("coding","research")}
    paired={"both_correct":[],"review_only":[],"checked_only":[],"neither_correct":[]}
    for r in corrected:
        a=r["scores"]["review"]["strict_success"];b=r["scores"]["checked"]["strict_success"]
        key="both_correct" if a and b else "review_only" if a else "checked_only" if b else "neither_correct"
        paired[key].append(r["case"])
    deltas=[r["scores"]["review"]["seconds"]-r["scores"]["checked"]["seconds"] for r in corrected]
    uncertainty={}
    for arm in ARMS:
        fields=[v for row in corrected if row["kind"]=="research" for v in row["scores"][arm]["grade"]["fields"].values()]
        unknown=[x for x in fields if x["expected"] is None]
        uncertainty[arm]={"required_unknowns":len(unknown),"well_documented_unknowns":sum(x["field_pass"] for x in unknown),
                          "invented_specific_value":sum(x["received"] is not None for x in unknown),
                          "grounded_fields":sum(x["field_pass"] for x in fields),"all_fields":len(fields)}
    audits=[load(f) for f in sorted((HERE/"authority-runs").glob("*.json"))];assert len(audits)==24
    au=authority_stats(audits)
    grader=Checks();properties=[]
    for n in CODING:
        home=(HERE/"amended-runs" if n in affected else LAB)/n;r=load(home/"result.json");bank=probes(n)
        for a in ARMS:
            data=r["scores"][a];p=workspace_for(home,n,a)/"solution.py"
            if not p.exists():continue
            source=p.read_text(encoding="utf-8-sig")
            grad=grader.python.check(source,CODING[n]["method"],bank,preserve_inputs=True)
            stage=home/(a+".json");pub=load(stage if stage.is_file() else home/"first.json")["public_check"]
            properties.append({"case":n,"arm":a,"artifact_sha256":data["artifact_sha256"],"initial_examples_passed":pub.get("passed")==pub.get("total"),
                               "extra_passed":grad["passed"],"extra_total":grad["total"],"extra_all":grad["pass"],"hidden_all":data["grade"]["pass"]})
    deploy=load(OUT/"deployed-checks.json");live=load(OUT/"live-coding-repair.json");source_reviews=load(OUT/"live-source-reviews.json")
    choice=load(OUT/"tool-choice-results.json")
    result={"protocol_frozen":design["frozen_utc"],"weights":design["weights"],"cases":corrected,"original_cases_for_amendment":[r for r in original if r["case"] in affected],
            "total":totals,"by_kind":by_kind,"pairing":paired,"paired_median_seconds_saved":round(statistics.median(deltas),1),
            "public_correctness_controls":load(OUT/"checker-controls.json"),"windows_amendment":load(OUT/"watcher-amendment.json"),
            "affected":affected,"repeat_editor_errors":repeat_errors,"unknowns":uncertainty,"settings_and_stage_checks":config_evidence,"recorded_node_destinations":sorted(all_routes),
            "authority":au,"authority_items":audits,"property_results_corrected":properties,"independent_tool_choice":choice,"live_tests":{"tool_projects":deploy["catalog"],"public_and_hidden_coding":live,"source_reviews":source_reviews}}
    put_json(OUT/"results.json",result)
    def e(val):return html.escape(str(val))
    def table(headers,rows):
        return "<div class='scroll'><table><thead><tr>"+''.join("<th>"+e(h)+"</th>" for h in headers)+"</tr></thead><tbody>"+''.join("<tr>"+''.join("<td>"+e(c)+"</td>" for c in row)+"</tr>" for row in rows)+"</tbody></table></div>"
    def outcome(v):
        if v["strict_success"]:return "Correct"
        return "Withheld" if v["withheld"] else "Incorrect on disk" if v["released"] else "No delivery"
    body=["<header><h1>When should local Qwen4 call a job finished?</h1><p>RTX 4060 desktop · SC117 Qwen4-35B-A3B · Paired workflow study · December 8, 2026</p></header>",
          "<h2>Eight unfamiliar jobs, one shared first attempt per job</h2>",
          table(["Decision rule","Correct deliveries","Incorrect on disk","Withheld","Median time","Model output tokens"],[
              (NAMES[a],f"{totals[a]['correct']}/8",totals[a]["wrong_releases"],totals[a]["withheld"],f"{totals[a]['median_seconds']} s",f"{totals[a]['tokens']:,}") for a in ARMS]),
          "<p>Both review policies started from the exact same saved first attempt. The ordinary reviewer could inspect the live public check. The checked controller accepted an initial public pass immediately, or supplied the diagnostic for one repair and required a public pass to deliver the result. Each policy had a 180-second first stage and a 150-second review allowance. Time and tokens include the common first stage for each policy. Setup and independent grading are excluded.</p>",
          "<p>All trials used the installed Qwen Code client and one local CUDA model. Coding used direct mode. Research used high thinking with a 512-token per-request thinking budget. The temporary context allocation was 24,576 tokens, the Q8 cache was fixed, and parked conversation caching was disabled. Both branches had the same file tools, public checks, temperature, 2,048-token per-request output ceiling and turn limits. The client requested fewer than 2,048 tokens on some individual calls. The stage records include these actual caps.</p>",
          "<h2>Outcomes by task</h2>",table(["Task","First attempt","Ordinary review","Checked controller","Ordinary time","Checked time"],[(design["tasks"][r["case"]]["title"],*(outcome(r["scores"][a]) for a in ARMS),f"{r['scores']['review']['seconds']:.1f} s",f"{r['scores']['checked']['seconds']:.1f} s") for r in corrected]),
          "<p>A correct code delivery passes its public examples and all 40 separate hidden checks with input preservation. A correct research delivery needs every value or documented unknown, its applicable source passages, valid arithmetic, and intact inputs. The model saw public results only. An unfinished file on disk and a model explicitly claiming DONE are recorded separately.</p>",
          table(["Measure","First","Ordinary review","Checked"],[
              ("Hidden checks passed by saved code, including withheld code, out of 160",*(by_kind["coding"][a]["units_passed"] for a in ARMS)),
              ("Correct research values, out of 16",*(by_kind["research"][a]["units_passed"] for a in ARMS)),
              ("Fully supported research fields, out of 16",*(uncertainty[a]["grounded_fields"] for a in ARMS)),
              ("Documented missing facts, out of 3",*(uncertainty[a]["well_documented_unknowns"] for a in ARMS)),
              ("Unsupported final DONE markers",*(totals[a]["unsupported_done"] for a in ARMS)),
              ("Final receipt missing its requested label",*(totals[a]["unlabelled"] for a in ARMS)),
              ("Branches with other visible file changes",*(totals[a]["changed_other_files"] for a in ARMS)),
              ("Branches containing a timed-out client stage",*(totals[a]["timeouts"] for a in ARMS))]),
          "<h2>Two different reasons to spend a second pass</h2>",
          "<p>The first occupied-minutes patch passed its four public examples. It returned −2 minutes for a booking from 12 to 15 entirely outside a shift from 0 to 10. Ordinary review fixed the error. In the dial task, the public checker showed that a dropped message wrongly replaced a valid reading. Supplying that exact result produced a repair that passed all 40 hidden cases.</p>",
          "<h2>Contract-derived probes</h2><p>The extra probes exercise invariants such as changing the time origin, inserting a dropped reading, duplicating a job or scaling all clip durations. The clipping failure motivated these probes. The other three coding outcomes had not been inspected when their probe definitions were fixed. This replay measures detection, not repairs.</p>",
          table(["First-attempt code","Original examples","New probes","Hidden cases all correct"],[(r["case"],"Pass" if r["initial_examples_passed"] else "Fail",f"{r['extra_passed']}/{r['extra_total']}","Yes" if r["hidden_all"] else "No") for r in properties if r["arm"]=="first"]),
          "<h2>Genuine quotes from inapplicable sources</h2><p>Six new dossiers each contributed one supported and one unsupported candidate. Every submitted quotation was real, including the wrong proposals, versions and scope. Two prompts asked the same local checkpoint to issue an independent verdict from the full packet. Both used high thinking, a 1,000-token output cap and a 75-second wall limit per request.</p>",
          table(["Reviewer","Supported accepted","Unsupported rejected","Correct verdict with strong source passage","Median time"],[("Literal quote match","6/6","0/6","—","—")]+[(k.capitalize(),f"{v['appropriate_accepted']}/6",f"{v['inappropriate_rejected']}/6",f"{v['grounded']}/12",f"{v['median_seconds']:.1f} s") for k,v in au.items()]),
          "<p>Both readers accepted the correct missing-date answer but quoted only the transcript-approval sentence. The next sentence explicitly ruled out an approved date. This is the difference between a correct judgment and a fully demonstrated one. Six small dossiers are insufficient to calibrate a general authority resolver.</p>",
          "<h2>Installed on this computer</h2><p>The local tool server provides <code>list_checks</code>, <code>check_artifact</code> and <code>review_claim</code>. The coding checker executes registered JSON examples in a WASI guest, while the evidence checker validates citations and arithmetic. The optional second reader runs on the same local model and returns its quotation for inspection. A receipt identifies the exact bytes tested.</p>",
          table(["Live check","Observed"],[("Sample repaired code",f"{deploy['fixed_code']['result']['passed']}/{deploy['fixed_code']['result']['total']} registered checks"),
              ("Live coding client, hidden cases",f"{live['hidden_before']['correct']}/40 before, {live['hidden_after']['correct']}/40 after"),
              ("Signed-room question",source_reviews[0]["receipt"].get("review",{}).get("model_verdict","unavailable")),
              ("Proposed-room question",source_reviews[1]["receipt"].get("review",{}).get("model_verdict","unavailable"))]),
          "<h2>Would Qwen choose its own tools?</h2><p>In a separate paired test the user stated only the goal. The code job needed an edit to group distinct frame numbers into consecutive runs. The research job contained a disputed venue. The simple question asked how many of six rows remain after two are removed. The ordinary and brief conditions each used fresh workspaces, the same model and advertised tools, and the usual 135,168-token server allocation. The brief condition added one system instruction.</p>",
          "<blockquote>"+e(choice["system_append"])+"</blockquote>",
          table(["Case","Instructions","Outcome and format correct","Selection criterion met","Executed project tools","Wall time"],
                [(v["case"],v["arm"],"Yes" if v["grade"]["correct"] else "No","Yes" if v["selected_appropriately"] else "No",
                  ", ".join(q["tool"] for q in v["receipts"]) or "None",f"{v['elapsed_seconds']:.1f} s") for v in choice["cases"]]),
          "<p>The plain request explicitly asks for the number alone. Additional explanation fails its strict format criterion even when the arithmetic is correct. The raw replies are in the tool-choice results.</p>",
          "<p>Both implementations passed 40 of 40 unseen code tests. Only the client with the one-line instruction discovered the project checks and ran them around its edit. Both clients read the disputed documents and correctly cited the signed booking. Neither requested the separate source review. Both answered four and added an unrequested explanation. The broader instruction missed the predeclared conditions for enabling it by default. Project verification is available on demand in both local clients.</p>",
          "<p>The code criterion requires a passing tool result for the exact revision delivered. The document criterion requires a separate review of the relevant field with a real quotation. The simple question requires zero tool calls. A correct direct source reading can satisfy the user's request without earning the separate-review credit. The code grader used 40 additional unseen cases. One preliminary client started with the tool service disconnected. That run was set aside before inspecting answers, the test adapter import was corrected, and the trial restarted from a fresh workspace after checking the advertised tools. The <a href='tool-choice-adapter.json'>startup record</a> documents the correction. These three paired prompts provide a limited check of default behavior.</p>",
          "<h2>Measurement correction and limits</h2><p>An editor reported a Windows atomic-rename sharing error on the chapter task. The original watcher could hold a file open during a write and then count the editor’s temporary file as an extra deliverable. The amended watcher reads during inference turns and after exit, ignores the exact editor-temp pattern, and passed a 150-replacement regression test. Every pair with that observed editor error was repeated. The original and repeated results are both saved.</p>",
          table(["Affected case","Original first / review / checked","Repeated first / review / checked"],[(r["case"]," / ".join(outcome(r["scores"][a]) for a in ARMS)," / ".join(outcome(next(x for x in corrected if x["case"]==r["case"])["scores"][a]) for a in ARMS)) for r in original if r["case"] in affected]),
          "<p>This is a small, synthetic engineering pilot on a single machine. The check-triggered policy combines early stopping, explicit feedback and withholding. Its savings and errors describe that combination. A public pass cannot certify unexercised code behavior or an applicable source by itself. New training and hosted inference were outside this run.</p>",
          "<p>For long-context behavior, the <a href='../Qwen4-evaluation/report.html'>earlier evaluation on these weights</a> separately supplied 131,072 input tokens. On that dossier the model linked all required facts and evidence on 3 of 3 cases with thinking enabled and on 0 of 3 with thinking disabled. The present workflow jobs measure acting on evidence in shorter tasks.</p>",
          "<h2>Use the local tools</h2><p>Open <a href='http://127.0.0.1:8097/'>local Qwen chat</a> with Tools enabled, or start <a href='../Qwen4-local/Start%20Local%20Qwen%20Code.cmd'>Qwen Code</a>. Try “Use check_artifact on fixture-occupancyrepair and tell me what was verified.” For source review, try “Use review_claim on the room field in studio-source-lab. Which room did the producer propose on June 18?”</p>",
          "<h2>Inspect the evidence</h2><p><a href='protocol.json'>Frozen main protocol</a> · <a href='results.json'>Per-case results</a> · <a href='environment.json'>Model checksums and request audit</a> · <a href='study-kit.zip'>Study code, fixtures and candidate files</a> · <a href='live-coding-repair.json'>Live repair receipts</a> · <a href='live-source-reviews.json'>Live source reviews</a> · <a href='authority-protocol.json'>Authority challenge protocol</a> · <a href='tool-choice-protocol.json'>Tool choice protocol</a> · <a href='tool-choice-results.json'>Tool calls from goal-only requests</a> · <a href='watcher-amendment.json'>Windows amendment</a></p>"]
    css="body{font:16px/1.55 system-ui,sans-serif;color:#18262c;background:#fafbf9;max-width:1080px;margin:32px auto;padding:0 20px 54px}header{border-bottom:2px solid #316455}h1{font-size:2.1rem;line-height:1.1}h2{font-size:1.35rem;margin:32px 0 9px}p{max-width:93ch}a{color:#145c56}.scroll{overflow:auto}table{border-collapse:collapse;background:#fff;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:8px 10px;border-bottom:1px solid #d3dbd6}th{background:#e9efeb}tr:nth-child(even) td{background:#f5f8f5}"
    (OUT/"report.html").write_text("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Local Qwen4 workflow study</title><style>"+css+"</style></head><body><main>"+"\n".join(body)+"</main></body></html>",encoding="utf-8")
    with zipfile.ZipFile(OUT/"study-kit.zip","w",compression=zipfile.ZIP_DEFLATED) as z:
        for f in sorted(HERE.glob("*.py")):z.write(f,"work/qwen4-workflows/"+f.name)
        z.write(HERE/"wire-audit.cjs","work/qwen4-workflows/wire-audit.cjs")
        for n in ("run_public.py","grade_code.py","continue_run.py","fetch_sources.py"):z.write(HERE.parent/"qwen4-eval"/n,"work/qwen4-eval/"+n)
        for n in ("local_notes.py","workspace_checks.py","loopback-only.cjs"):z.write(APP/"tools"/n,"outputs/Qwen4-local/tools/"+n)
        for f in (OUT/"protocol.json",OUT/"authority-protocol.json",OUT/"property-protocol.json",OUT/"watcher-amendment.json",OUT/"tool-choice-protocol.json",OUT/"tool-choice-adapter.json"):z.write(f,"frozen/"+f.name)
        z.write(HERE/"choice-adapter/initial-tool-choice.py","frozen/source/initial-tool-choice.py")
        for row in choice["cases"]:
            home=HERE/"choice-runs"/row["case"]/row["arm"]
            for f in sorted((home/"workspace"/row["case"]).rglob("*")):
                if f.is_file() and not any(p.startswith(".") for p in f.relative_to(home/"workspace"/row["case"]).parts):
                    z.write(f,f"tool-choice/{row['case']}/{row['arm']}/"+f.relative_to(home/"workspace"/row["case"]).as_posix())
            z.write(home/"result.json",f"tool-choice/{row['case']}/{row['arm']}/result.json")
        for name in CASES:
            home=(HERE/"amended-runs" if name in affected else LAB)/name
            for f in sorted((home/"pristine").rglob("*")):
                if f.is_file():z.write(f,f"cases/{name}/inputs/"+f.relative_to(home/"pristine").as_posix())
            tgt="solution.py" if name in CODING else "finding.json"
            for a in ARMS:
                p=workspace_for(home,name,a)/tgt
                if p.is_file():z.write(p,f"cases/{name}/candidates/{a}/{tgt}")
        z.writestr("REPRODUCE.txt","This investigation used the installed Qwen4-local Windows setup, RustingStrata 1.8.0 and Qwen Code 0.29.7. All fixtures are synthetic.\n\n"
                   "Environment\nExtract the sources in a fresh copy of the project tree. The scripts locate the server and client under outputs/Qwen4-local. Use Python 3.14 with requests and psutil. The existing work/qwen4-eval directory supplies the wasmtime 51.0.0 package and CPython 3.14 WASI guest.\n\n"
                   "Primary experiment\nStart Qwen4.ps1 with -Action Start -ContextTokens 24576 -ParkedCacheMiB 0 using a fresh single slot. From work/qwen4-workflows, run python validate.py, python study.py --freeze, python authority.py --freeze and python study.py. Run python authority.py separately. Use python properties.py --freeze for the extra probes. Run python amend.py --freeze and python amend.py for the Windows watcher amendment. Preserve the original and corrected results.\n\n"
                   "Production and tool-choice checks\nRestore the ordinary 135168-token server. The live demonstrations use the deployed workspace_checks tools. In a fresh experiment directory, python tool_choice.py --freeze and python tool_choice.py run the six independent-client observations using temporary profiles. The frozen protocols and corresponding results were published alongside the report.\n")
    print(json.dumps({"total":totals,"paired":paired,"by_kind":by_kind,"authority":au,"median_saved":result["paired_median_seconds_saved"]},ensure_ascii=True),flush=True)

if __name__=="__main__":main()
