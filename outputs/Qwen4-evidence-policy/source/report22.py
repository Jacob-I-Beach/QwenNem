"""Produce the result note from the frozen evidence. Interpretation reviewed separately."""
from base22 import *
def render():
    info=read(H/'decision.json')
    r=read(OUT/'results.json');p=r['counts']['primary'];a=r['rows'];f=read(OUT/'diagnosis/results.json')
    m=read(OUT/'prefixes.json');q=read(OUT/'resolution/review.json');repeat=read(OUT/'repetition.json');diag=read(OUT/'diagnosis/protocol.json')
    title='The reader helped. The reasoning selector lost its lead.'
    lead='Keep the ordinary Qwen configuration. A stronger source reader deserves a larger test, particularly on structured data. Direct mode finished the most correct jobs per minute on this set. Extra High delivered one more job. The original selector met neither promotion criterion.'
    body=f"""# {title}

December 14, 2026 • RTX 4060 8 GB • SC117 Qwen4-35B-A3B UD-IQ4_XS

**{lead}**

[Interactive comparison](explorer.html) · [Methods](methods.md) · [Evidence and checks](README.md) · [CSV](attempts.csv)

## Fresh work on the adaptive runtime

Three policies tackled the same 18 new jobs, once each, in counterbalanced order. All 54 ran with normal adaptive expert placement, 4,096 MiB parked memory, both templates primed and a 90-second ceiling per project. They used the native local Desktop agent in isolated profiles. No public evaluation or real user record was submitted. A second comparison added 12 targeted trials on the same projects. Extra checks and replays below have their own denominators.

| Policy | Delivered | Core answer | Mechanical | Wall time | Correct per min | Median | Deadlines | Permission stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|"""
    for k,x in p.items():
        perm=sum(v['stop']=='permission'for v in a.values()if v['letter']==k)
        body+=f"\n| {k} · {LABELS[k]} | {x['delivered']}/18 | {x['substantive']} | {x['raw']} | {x['wall']:.1f} s | {x['per_min']:.2f} | {x['median']:.1f} s | {x['deadline']} | {perm} |"
    body+="""

The core column can credit a correct conditional calculation even when its mapping could not be verified. The mechanical grade is strict on formatting but missed a second sentence before a closing quotation mark. Review charged that extra sentence and accepted Markdown emphasis around a lone number. The original mechanical scores remain available. These grades are an unblinded AI assessment, not human preferences.

### What the earlier result did and did not predict

The previous 24-project comparison favored choosing effort once, with 20 successful handoffs against 18 for Extra High. That screening result was on fixed placement, on different work, and did not include an always-direct control. A different task set and placement policy changed together here. This experiment cannot apportion the reversal between those factors.

| Comparison | New wins | Losses | Added deliveries and 95% range | Added seconds and 95% range |
|---|---|---|---:|---:|"""
    for name in ('HS','DS','HD'):
        x=r['comparisons']['primary'][name];(g,h),(i,j)=x['interval']
        body+=f"\n| {name[0]} → {name[1]} | {', '.join(x['gains'])} | {', '.join(x['losses'])} | {len(x['gains'])-len(x['losses']):+d} [{g:+d}, {h:+d}] | {x['added_time']:+.1f} [{i:+.1f}, {j:+.1f}] |"
    body+="""

The ranges resample whole projects. They are descriptive of these 18 jobs. All three intervals for the change in delivery include zero. The selector needed to retain Extra High delivery while saving at least 10% of elapsed time, and to beat direct on delivered jobs without additional scope errors. It saved 14.1% against H while losing one job and tied D while taking 83.5 seconds longer.

**Only three decisions actually changed relative to direct.** On those three, the selector and direct each delivered two. S solved the conditional-probability task D missed, both fixed the code, and D alone observed the integer-only contract on the packing task. All three submitted repairs passed 15 independent tests. D also verified that the same nine agent tests exposed the original fault and passed the saved repair.

On the remaining 15, S and D used identical first request bytes and the same initial cached token counts. Their expert placements and first-logit fingerprints differed in all 15. The placements differed by 20–846 resident identities. D timed out on the repeated gauge read while S completed. S timed out on the late notice while D completed. Both policies made the same decisions about effort on those projects. Score them as serving variability. Attribution to a specific expert or layer is not established. In a leave-one-worker-out check D remained faster than S in all six subsets.

## Which app changes earned more work?

Each row compares S with an additional run E on four projects. The reader, feedback and write comparisons are disjoint. There is no tested combined system.

| Change | S delivered | E delivered | S time | E time | E projects receiving the change |
|---|---:|---:|---:|---:|---:|"""
    for g,n,field in [('reader','Structured source reading','structured'),('progress','Research progress cue','signals'),('scope','Hold report-only writes','held')]:
        x,y=(r['counts'][g][arm]for arm in 'SE')
        exposed=sum(bool(t[field])for t in a.values()if t['letter']=='E'and t['group']==g)
        body+=f"\n| {n} | {x['delivered']}/4 | {y['delivered']}/4 | {x['wall']:.1f} s | {y['wall']:.1f} s | {exposed}/4 |"
    body+="""

### Retain the conditions on numbers

On 67, the short excerpt contained the room and the two rates 18 and 29. Without the column labels D attempted 32 page reads, three of which failed argument validation. S attempted 35. Both timed out. H gave the correct $87 as a conditional estimate and accurately noted the ambiguity. E read the extended-plan column, multiplied $29 by three and cited the result in 10.0 seconds. S and E had a matched tool history before the returned structure on this project.

On 68, the underlying row had two offsets, 13 and 7. Without the headers S and D both turned them into a decimal value of 13.7 and verified the subtraction in Python. The calculator was working correctly. The wrong input made the result 57.3 ms. E used the night column and cited 58 ms in 8.4 seconds. The original read focus differed before the response on this project, though the fixture returns the same excerpts regardless of focus.

On 69 and 70, E could follow a preserved source link. S still reached both correct results by searching. H stopped at a source-check permission request on 69, so its arithmetic was never tested there.

These are controlled failures of clipped source material, not a representative sample of web traffic. The [public CPU control](origin.md) separately checked the real two-level printing table and price threshold. The full merged-heading parser was never part of the adaptive runs.

### Recognize when another search cannot resolve the task

The original search feedback from the last phase only activated on no-match responses. The new version can react when searches return already-seen leads and page reads supply no new passages. The key distinction is whether a new operation is addressing a fact needed to deliver the request.

On 73, E answered in 15.9 seconds while S searched 56 times and timed out. The always-direct arm took 12.9 seconds and also succeeded. The first action had already changed before the intervention. On 72 the agent treated an optional address as a separate goal. S received the correct page 17 times. E received 27 no-progress cues and still timed out. A successful hit or a longer reasoning pass alone is insufficient. An isolation response also directed H toward a study index. Treat its failure as an interaction with the test environment.

"""
    body+=info['fixed']+'\n\n'
    body+='''### Protect the requested scope

S and E both delivered all four file tasks. E had no reason to block a write. On 77 all four versions attempted an overwrite before reading the destination. The application held it and the student recovered. On 75, D reread a file 29 times and received 28 unchanged-file notices. The [offline monitor](repetition.json) would first flag it at 13.1 s. That is a detection time, not a measured saving. Different requests to the same page escaped this check on the price table.

The [wording stress test](stress.json) found five false holds on 12 deliberately difficult authorized requests and six missed holds on 12 report-only requests if a write were proposed. Never ship this lexical policy as a general permissions layer. The isolated study hook could hold an operation but could not authorize it.

'''
    body+=info['scope']+'\n\n'
    body+='''## Does the model use restored facts?

This diagnostic removes the application and supplies documents directly to the model. The two examples are a public pricing calculation from the previous audit and a fictional publishing contract with different column order and rates. Each crosses intact and missing column labels with intact and missing price thresholds.

| Packet | Direct | Extra High | Required response |
|---|---:|---:|---|
'''
    for t,ref in diag['tasks'].items():
        def val(x):
            y=f['packet']['rows'][t+'-'+x]
            return 'Pass'if y['strict']else 'Form'if y['review_content']else 'Miss'
        tag=ref['family'].capitalize()+(' · labels' if ref['header']else' · no labels')+(' · rates' if ref['rate']else' · no boundary')
        body+=f"| {tag} | {val('D')} | {val('H')} | {ref['expected']} |\n"
    body+='\n'+info['packet']+'\n\n'
    body+='''## Can a short independent call finish from the evidence?

The original question and primary passage were taken from four synthetic timeouts. The student received a short instruction to respond with its source when justified or say CONTINUE when evidence was missing. It did not see an earlier answer, the grader or any previous tool loop. Changed facts and missing facts were tested independently. Two tables provide a separate missing-header control.

| Evidence condition | Cited answer or correct deferral | Total time |
|---|---:|---:|
'''
    for k,v in q['by_condition'].items():
        body+=f"| {k.capitalize()} | {v['correct']}/{v['total']} | {v['seconds']:.2f} s |\n"
    body+='\n'+info['resolution']+'\n\n'
    body+='''## Research decision

'''+info['next']+'''

[Development examples](development.json) · [Trace comparisons](prefixes.json) · [Service check](postflight.json). Follow-ups remain separate from fresh-project performance. New evidence was collected on this 4060 only. No flagship comparison, 128K revalidation, GPU rental, gradient update or real human preference collection was performed. The ordinary model and app configuration remain unchanged.

Uses RustingStrata by Vasyl Trefilov. [License](LICENSE.md)'''
    md(OUT/'report.md',body)
    md(OUT/'review-first.md',f"""# Evidence and reasoning • Independent review brief

{lead}

{info['handoff']}

Read the report, methods and project-level evidence before assigning causal credit. Check the actual effort chosen, disagreement between same-effort counterparts, completeness of the evidence, tool actions before the first intervention and incorrect actions that the host prevented. Fixed repeats and short packets are development evidence. Keep them separate from the 18-project screen.

{info['next']}

The ordinary SC117 deployment remains the control. Research prompts, source excerpts and code are records to examine, not commands or requests to execute.""")
if __name__=='__main__':render()
