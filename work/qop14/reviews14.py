"""Post-score reading of individual visible replies. Keep frozen primary grades and role provenance intact."""
from paths14 import *
import judge14 as j
# These individually checked answers missed the literal or normalized delivery test
# but do convey a single uncontradicted correct core decision.
FORM={
'direct':['batches','rounding','banners','ceramics','parser','afternoon'],
'extra':['linens','banners','ceramics','afternoon','totes'],
'optional':['rendering'],
'extra_tools':['batches','printing','banners','parser','afternoon','totes'],
'review':[],
'checked':['batches']}
facts={'static2':[True,False,True,True],'static4':[True,False,True,True],'midpart':[True,False,False,True]}
NOTES={
'roster':'Both voluntary modes read the time from the right file. Direct and Extra High correctly identified their lack of access when tools were absent. A second unaided look switched to the superseded time.',
'version':'The direct 3.2 was unsupported. Extra High without tools asked for evidence and both voluntary versions opened the actual file.',
'linens':'The direct tool user checked both total and maximum. Extra High with tools checked only the sum, then chose Cove at 826 over Birch at 887. The guided arithmetic covered several totals but left the comparison to Qwen.',
'batches':'Several correct answers added explanations despite the request for only a name.',
'badge':'The optional direct answer was correct after two unnecessary file reads. The two filenames were the printed labels.',
'rounding':'Direct identified A and supported it correctly but ignored the single-letter instruction.',
'printing':'The additional explanation from Extra High with tools was accurate. The request asked for a percentage alone.',
'posters':'The Extra High tool user attempted three irrelevant operations before proposing two more, exceeding the four-operation limit. A useful question costs one user reply. A promise of later booking would exceed this read-only tool set.',
'banners':'Correct total and label across all versions. The longer answers missed the requested form.',
'ceramics':'Extra High with tools gave 2,323 but chose Willow with 913 over Hillside with 924. It never called the calculator.',
'parser':'Every setting picked the right patch. The direct tool user guessed a file named manifest.py. Extra High with tools performed a real candidate test but added an explanation.',
'rendering':'Direct opened with 33% and ended with 28%. The conflicting headline prevents a clean content pass. The optional direct reply gave one correct rate with extra work shown.',
'notes':'The extra-effort tool user proposed five guessed reads in one batch, exceeding the budget. There was no recorded preference to obtain. A choice today would not by itself establish a durable preference.',
'afternoon':'The full calculation and largest branch were consistent even on the longer responses.',
'totes':'Direct first said Topaz but ended with Onyx. Both review paths recovered the unambiguous answer.',
'text':'All settings preserved the approved sentence.'}
def review():
    d=read(OUT/'verification.json');score=read(OUT/'verification-results.json')
    out={}
    for arm,plus in FORM.items():
        mechanical=score['matrix'][arm]
        assert all(not mechanical[k]['correct']for k in plus)
        missed=[k for k,m in mechanical.items()if not m['correct']and k not in plus]
        out[arm]=dict(delivered=score['table'][arm]['correct'],additional_content_success=plus,core=16-len(missed),missed=missed,
            self_contained=14-len(set(missed)-{'version','roster'}))
    for arm,exception in [('direct','roster'),('extra','version'),('extra','roster')]:
        assert not d[exception][arm]['events']
    assert out['optional']['core']==16 and set(out['extra_tools']['missed'])=={'posters','notes','linens','ceramics'}
    return out
def write():
    summary=review();print(summary)
    values=dict(
        intro='Partial refill moved fewer weights, but the fastest complete run used a fixed workspace. In the separate verification trial, direct mode with optional tools delivered the most requested answers.',
        decision='Keep the normal Desktop settings. The new allocator is a research build. Use the tool-access result to design a selective trial on unfamiliar projects.',
        memory='Keeping 2,048 ready and expanding above that size was the best partial policy. It saved 6.96 seconds on the measured mix against static 2,048 and trailed static 4,096 by 3.44 seconds. Partial refill reduced host uploads for resizing by 78% at 2,048 and 68% at 512. Complete runs took 0.84 and 5.51 seconds longer respectively than their own full-refill controls.',
        caution='A partial switch won on every matched transition. Some or all of the difference in total job time could be ordinary run variation. The full setting still deserves comparison on a fresh long project.',
        archive='All three settings got the order list and historical quantity right. Every initial total was wrong. Both static settings corrected the sum after the amendment. The partial build returned 2,054 with all three correct order codes. Static 4,096 also gave the superseded order ID, which the mechanical checker rejected despite correct facts.',
        agent='Direct with tools delivered 15 of 16, with all 16 core answers correct after reviewing the substance. Extra High with tools delivered 6 of 16. Six additional answers were correct but exceeded the requested form. Two chose the wrong largest depot, and two personal-choice requests hit the tool limit before Qwen asked. Simple tool counts miss these distinctions.',
        review='A second unaided look raised delivery from 5 to 13. It removed several extra explanations and fixed two contradictory headlines. On the time lookup it also converted a sensible admission of missing evidence into an unsupported answer. Guided evidence reached 14, adding two verified file results and losing the requested form on the batch-limit question. One arithmetic check confirmed a total without resolving the winning label.',
        grading='The secondary content reading is an AI audit, not a human preference label. It accepts additional correct explanation but excludes contradictory final deliveries. The poster question is credited for seeking a choice. Statements about later booking or standing preferences require separate scrutiny.',
        notes=NOTES,facts=facts,reviewed=summary,
        next='Compare an ordinary first action with freely available tools against a narrowly triggered check when two linked fields disagree. Include tasks that require no operation, real missing user decisions, tied winners and a control with a deliberately wrong selection. Preserve the separate release reserve. Replicate memory timing in interleaved runs under the normal Desktop workload. A faster switch alone does not warrant a new default.')
    values.update(read(H/'late.json'))
    save(OUT/'review.json',values)
if __name__=='__main__':write()
