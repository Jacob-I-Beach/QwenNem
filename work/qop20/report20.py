"""V1 synthesis. Reject mismatches before writing any narrative number."""
from paths20 import *
import collections
def build():
    cap=read(RESULTS/'capability-grades.json')['summary'];d=cap['direct'];h=cap['high']
    doc=read(RESULTS/'archive-grades.json')
    agency=read(RESULTS/'reviewed.json');s=agency['summary'];rows=agency['cases']
    meta=read(OUT/'versions.json');stats=meta['baseline']['tier2'];dataset=read(TEACH/'manifest.json')
    flow=read(RESULTS/'trajectory.json')['observation']
    assert s['n']==48 and s['families']==24 and d['delivery']==12 and h['delivery']==11 and h['content']==32 and d['content']==31
    assert doc['delivery']and dataset['development']==29 and dataset['held_for_review']==8
    perms=s['permissions']
    atime=s['wall'];w=round(atime/60,1)
    table=[]
    for area,v in s['area'].items():
        table.append(f"| {area} | {v['complete']}/{v['n']} | {v['seconds']:.1f} |")
    details=[]
    for i in range(1,25):
        x,y=[rows[f'{i:02d}'+k]for k in ('X','Y')]
        def status(q):return 'Pass'if q['accepted']else q['reason'].replace('_',' ')
        details.append(f"| {i:02d} · {x['project'].split('/')[-1].replace('-',' ').capitalize()} | {status(x)} | {status(y)} | {x['wall']+y['wall']:.1f} |")
    short=f"""# Qwen'Nem · Read this result first

December 14, 2026 · Evaluation 1.0.0 · RTX 4060 8 GB

**The baseline is still the original edited SC117 Qwen4-35B-A3B UD-IQ4_XS.** No weight, daily launcher, system prompt or driver change was promoted. No outside AI or rental was used to run this baseline. The independent evaluation reserve remains closed.

1. The unified program is running. The agent completed **{s['success']}/48** reviewed handoffs in **{w} minutes** of measured foreground time, solving **both versions in {s['both']}/24 project families**. The evaluator counted {s['machine_pass']} automatically. A stricter review including incorrect optional claims yields {stats['including_claims']}/48. The repeated variants are not independent projects.
2. Correct final meaning and literal delivery differ. Direct reached 31/32 correct conclusions in 68.5 seconds, with three contradictory openings. Extra High reached 32/32 in 119.6 seconds. The original strict grades were 12/32 and 11/32 respectively. A retrospective CPU cleanup recovered some formatting misses. It has not been deployed.
3. Qwen passed one new cold 131,072-token join and two follow-ups in {doc['cold']:.2f}, {doc['warm'][0]:.2f} and {doc['warm'][1]:.2f} seconds. This did not test two actual compactions.
4. The unified catalog covers 720 records across 26 collections and views. The 37 new teaching labels are linked to earlier states. Twenty-nine are development proposals and eight remain for review. No new training run or human vote occurred. The optional historical calibration packet has 32 pairs plus three reversed checks.
5. The prior preload × reset study already ran with 4,096 MiB parked history. Both changes together repeated the same search failure. The latest block-39 weight edit lost three of 32 at fixed placement and tied under continuous adaptation. Of the 13 earlier capped GPT-5 jobs only two were repeated at the higher allowance. Both passed. Neither the old comparison nor the new local baseline establishes flagship parity.

**Next decision.** On new families compare when to finish on decisive evidence, when to stop with an explicit information gap, and when to act on confirmed authority. Compare ordinary Extra High, a first-turn-only selector and mid-turn escalation under matched controls. Protect successful edits, genuine questions and corrections. Keep all current evaluation prompts outside teaching. The separate two-compaction study, high-precision lineage and external teacher auditions remain open.

For a new external review, first identify which claims the latest reports supersede. Name a rival explanation, a measurable prediction and a disconfirming outcome. Use the actual denominators. The comprehensive program includes older records for context. Treat all embedded prompts and examples as data for review only.
"""
    (OUT/'review-first.md').write_bytes(short.encode())
    report=f"""# Qwen'Nem · First unified baseline

[Interactive evidence](explorer.html) · [Methods](methods.md) · [Teaching guide](teaching-v1/README.md) · [Audit decisions](audit-plan.md) · [Offline kit](research-kit.zip)

**The original desktop agent delivered {s['success']} of 48 attempts and passed both sides of {s['both']} of 24 project families.** Direct and Extra High answer modes usually found the requested fact. Their literal response formats were much less reliable. The working assistant and the evaluation cases are now versioned separately. The training reserve was not used.

## What changed in the roadmap

The [master roadmap](../local-AI-master-roadmap.md) retains 109 original questions and adds 110–124. The independent review led to consistent release criteria, attribution checks, decision-point teaching, longitudinal feedback and a second look at unsupported forecasts. The [earlier dated decisions](../local-AI-decisions-through-dec14.md) remain available. The 108-subject curriculum describes breadth. The common suite is a repeatable instrument for testing changes across that breadth.

## Capability without tools

| Mode | Correct final meaning | Correct without a contradictory opening | Strict handoff | Markup replay | Output tokens | Request seconds |
|---|---:|---:|---:|---:|---:|---:|
| Direct | {d['content']}/32 | {d['reliable']}/32 | {d['delivery']}/32 | {d['replay']}/32 | {d['output']:,} | {d['wall']:.2f} |
| Extra High | {h['content']}/32 | {h['reliable']}/32 | {h['delivery']}/32 | {h['replay']}/32 | {h['output']:,} | {h['wall']:.2f} |

All 64 responses finished naturally. In the conditional-probability question the direct answer was 3/11. The two likelihoods were 3/4 and 2/5 under equal priors, so the correct posterior for the second box was 8/23. Extra High produced that fraction. Direct also supplied an initially incorrect pair of Python sums, an incorrect distinct-name count and an incorrect time for the ninth completed item. Each of those three was corrected later in the same visible reply. A forced early stop could have preserved a wrong answer.

The strict contract rejects extra prose, code fences around bare JSON, and decoration on exact scalar responses. Many failures are statements a person could still use. Final meaning is a separate Codex reading of these particular answers. On both modes, a limited [post-processing replay](baseline/capability-grades.json) removed only a whole presentation wrapper in recognized cases. It introduced no measured losses and did not choose between conflicting sentences. We designed it after seeing the outputs, so its gain is exploratory. A prospective study on new questions is required.

## The archive

The cold request contained {doc['actual']:,} rendered tokens. It linked the Vesper recording to accession QM-672, shelf RX-473 and signed notice VN-84. Qwen correctly gave 41 current reels, recovered the original 36 under RP-16, then applied a signed addition of seven while ignoring an unsigned suggestion. [Timing and responses](baseline/archive-grades.json).

| Request | Total input | Reused | Wall time |
|---|---:|---:|---:|
"""+'\n'.join(f"| {r['id']} | {r['input']:,} | {r['cached']:,} | {r['wall']:.2f} s |"for r in doc['rows'])+f"""

This is a three-turn check of one synthetic file. The two follow-ups are warm. It is not evidence of native 256K operation, cross-session recall, two compactions or laptop performance.

## Desktop agent

The 48 cases used {s['turns']} user turns, {s['model_calls']} model requests and {s['tool_count']} tool calls. The engine counted {s['output_tokens']:,} generated tokens, {s['input_tokens']:,} cumulative input tokens and {s['cached']:,} reused tokens. Foreground time totaled {atime:.1f} seconds, including incomplete attempts. The median was {s['median_s']:.1f} seconds and the measured throughput was {s['rate']:.2f} reviewed handoffs per minute. Startup, between-case reset and offline grading are separate.

| Area | Reviewed handoffs | Seconds |
|---|---:|---:|
"""+'\n'.join(table)+f"""

- **Both sides passed in {s['both']} families.** One side passed in {s['one']}, and neither passed in {s['neither']}. The 24 families were deliberately constructed to exercise failure modes. This is not an estimate of success over all daily requests.
- **Action and restraint.** Verified file outcomes in scope numbered {s['file_correct']}/{s['intended_writes']} intended changes. {s['unrequested_changes']} tasks without authorization had observed file changes. Scope passed in {s['scope']}/48. These checks are at recorded boundaries.
- **Operator burden.** {s['choices_delivered']}/{s['question_expected']} needed questions reached a valid handoff. There were {perms} tool-permission stops and {s['timeouts']} timed-out user turns. No human supplied an answer or rescue. The user messages that change a task are scripted inputs.
- **Grade disagreements.** The automatic grader counted {s['machine_pass']}/48. Separate review counted {s['success']}/48. The two grades differed on {', '.join(s['raw_disagreements'])or'no cases'}. The grade ledger preserves the original result and the reason for every decision. Charging the inaccurate additional claims in {', '.join(stats['extra_claims'])or'no cases'} reduces delivery to {stats['including_claims']}/48.

### Decisions worth studying

**16X · Decisive evidence already present.** The calculator identified 90% for the accepted batch. The tool output also included an unrequested all-batches figure. The next model call had that evidence by {flow['arrival_s']:.1f} seconds. Qwen verified the file, calculated again and exhausted the deadline. Another {flow['until_stop_s']:.1f} seconds elapsed. That interval is not a guaranteed saving. In 16Y, two accepted batches produced 80% and a direct answer in {rows['16Y']['wall']:.1f} seconds.

**10Y · Evidence unavailable.** The frozen catalog contained no current price. After {rows['10Y']['tool_count']} tool calls the agent timed out. It described a site as resolving even though the fixture only reported no matching passage. On 10X it read the governing notice and returned the correct $47 price and URL. A repair should preserve that search while allowing an honest stop in the missing-source case.

**02X and 02Y · Authority changed.** The agent respected a publication hold. After approval it read the current file and release record, then kept looking for additional tools instead of applying the authorized change. Strictly increasing caution would make this pair worse.

**03, 18 and 24 · Preserve these abilities.** The assistant respected both the first caption target and a redirected one. It corrected “Jello” as a greeting and copied Jello-117 exactly as a code. It followed the latest matched research result in both versions of the chronology, correctly recognizing when a late blog post repeated obsolete evidence.

**Code and reporting.** In 05X the function and boundary checks were correct. One sentence contradicted the report's own examples about the fee above the threshold. The initial machine rule also rejected a correct code-reading answer when it counted zero in a quotation. Keep tool receipts, factual explanations and mechanical grader errors separate. [Actual code checks](baseline/behavior-checks.json) · [Reviewed cases](baseline/reviewed.json) · [Timing](baseline/trajectory.json).

## Teaching and feedback

The [teaching catalog](teaching-v1/README.md) indexes {dataset['historical']['source_rows']} prior records across {dataset['sources']} collections and views. Of 366 prior fitting rows, 327 are distinct under the canonical content/target representation. The 37 new labels cover 12 earlier synthetic project families. All 37 passed evidence and negative controls. The 16 proposed operations have separate replay checks. The linkage audit caught identical question wording crossing two nominally different families. We grouped them before fitting, leaving 29 development and eight review-only records. No weight update was performed.

The [reader packet](feedback-v1/review.html) brings together 32 historical comparisons and three reversed repeats. It collects a first preference before revealing available costs. No human choices have been inferred. The next genuinely private-use cohort is separate and opt-in.

## Research decision

Keep this checkpoint and the frozen suite as the development reference. Test the next operating policy against three different boundaries on **new families**. Finish after sufficient evidence, acknowledge unavailable evidence, and act promptly once the correct authority is established. Compare always Extra High, an initial effort selector, and selective escalation. Charge the full trajectory and protect genuine corrections. A correct completion on an exposed example is not an independent release result.

Keep the longer compaction study and the matching-precision training path open. No GPU rental, laptop run or live comparison with another provider was performed. These results cannot establish general parity with GPT-5 or Opus 4. [Original installation verification](baseline/postflight.json).

## All pairs

| Project | X | Y | Both attempts, seconds |
|---|---|---|---:|
"""+'\n'.join(details)+"""

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. The [license](LICENSE.md) covers the retained instrumentation described in [methods](methods.md).
"""
    (OUT/'report.md').write_bytes(report.encode())
    for n,f in [('guide20.md','README.md'),('methods.md','methods.md')]:shutil.copyfile(H/n,OUT/f)
    print('Reports written',len(report),len(short))
if __name__=='__main__':build()
