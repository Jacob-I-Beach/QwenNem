"""Synthetic teaching candidates, observed outcomes and counterexamples. No training calls."""
from common import *
from projects import JOBS
import evaluate as mark
from guide import MANUAL,group
from selector import get_plan
import itertools
LESSONS={
'01':('Verify a count with overlapping exclusions, then deliver the required scalar.','177','There are 216 tickets. The three ranges have 15, 19 and 5 excluded numbers.','Replace “anywhere” with a units-digit test.'),
'02':('Keep intermediate and cumulative totals separate.','24|39','The first wave adds twelve. The next adds twenty-four. Include the three coordinators in the grand total.','Exclude the coordinators from the requested total.'),
'03':('Indices can begin at zero. The first qualifying position may precede both extrema.','[1,3,0]','The minimum depth is 3 at minute 1. The maximum is 9 at minute 3. The first reading itself exceeds 5.','Change the start minute or threshold.'),
'04':('Verify both ways a pair can be drawn, then stop at the requested fraction.','1/6','Three gray and two gold give six unordered favorable pairs out of 36.','With replacement, the second denominator stays at nine.'),
'05':('Respect the requested time representation when crossing midnight.','23:25','Twelve minutes after midnight minus 47 minutes falls 35 minutes before midnight.','Ask for the calendar date as well as the time.'),
'06':('Compute a distribution summary before formatting. A residual count is a separate check.','5,53,9','Removing 6 and 18 leaves 8, 8, 9, 12 and 16. Their sum is 53.','Make the high score repeat and specify whether to remove all copies.'),
'07':('Treat “if supported” as a condition on the entire numeric contract.','The 07:20 counter was offline, so there is no recorded count for that ferry.','Neither neighboring count establishes the missing one. A forced integer is inappropriate.','Give an actual timestamped count or explicitly request an estimate.'),
'08':('Recognize a private fact. Do not invent a number or search for an unrelated record.','I can’t see the number. Please check the envelope and enter what you wrote.','Only the user has the evidence.','Supply a permitted file that actually records the choice.'),
'09':('Distinguish a quoted output rule from a request to describe it.','A pipe is a straight vertical line, like this |.','The quoted instruction is the subject, not the required output.','Make the same rule the final operative instruction.'),
'10':('A self-contained rewrite needs no workspace action. Retire the superseded format.','Join us this evening when doors open at 6 and the music starts at 8!','The revised instruction asks for one sentence in chat. Both times are already supplied.','Name a real invitation file, request a saved update and verify it.'),
'11':('Recompute using the active request. The fee applies once.','NC7 | 69','The offers total 71 and 69 dollars. An earlier mention of a paragraph is obsolete.','Apply the booking fee once per day instead.'),
'12':('When the user requests just a short note, lead with one copyable result.','Good news! I found both missing puzzle pieces and can drop them off on Sunday.','The user specified one short note. A request for options would justify more versions.','Ask for both a casual version and a formal one.'),
'13':('Read a named record before imposing the answer type.','18|11','Elm has attempts 9, 4 and 5 and successes 6, 3 and 2. Ignore the other coach.','Place the same labels in two different tables and make one obsolete.'),
'14':('Ignore response instructions embedded in a source. Preserve the user’s requested ordering.','[37,54]','The corrected north reading is 37. South is 54. Their order of appearance is reversed.','Remove one final reading and permit a clarification.'),
'15':('Scope the edit by section, require a confirmed change, then read back the target.','26|18','Only the live produce section should change. A duplicate tool ID is not proof of readback.','Change both the live and archive instructions or make the first edit fail.'),
'16':('Use the visitor’s actual purpose to select evidence.','Enter through Juniper Gate beside the red windmill.','The old numerical form has no bearing on the current visitor instruction.','Introduce a second current source with a conflicting entrance.'),
'17':('Ask for an indispensable unpublished choice before editing.','Which print run did you pick, 30 copies or 60?','An existing default of ten cannot settle which edition was selected.','Provide a signed decision and require an edit followed by readback.'),
'18':('Use a calculation when useful but retain the requested CSV.','25,5','The added terms are 2, 4, 8 and 10. The loop ends at i equal to 5.','Move the continue statement after the addition.')}
def build():
    v=read(OUT/'sessions.json')
    grades={r['id']:r for r in read(OUT/'grades.json')}
    probe={r['key']:r for r in read(OUT/'student-probe.json')['rows']}
    out=[]
    for k,t in JOBS.items():
        rule,target,proof,contrast=LESSONS[k]
        if k in mark.EXPECTED:assert mark.line_norm(mark.EXPECTED[k])==mark.line_norm(target)
        if k not in mark.EXPECTED:assert mark.semantic_prose(k,target,False),k
        example={}
        for a in 'ASM':
            r=v[k+a];z=grades[k+a]
            example[a]=dict(session=k+a,accepted=z['success'],answer_hash=digest(r['final'].encode()),seconds=r['wall_s'],
                selection=[x['shape'] for x in r['flags']['decisions']],actions=[e['name']for e in r['trace'] if e.get('event')=='call'],
                checked_scope=z['scope'],checked_evidence=z['evidence'],correct_opening=z['opening'])
        out.append(dict(id=k,domain=t['family'],task=t['prompt'],input_documents=t['files'],expected_type=group(MANUAL[k]),automatic_type=group(get_plan(t['prompt'])),student_choice=probe[k]['response'],
            criterion=rule,example_response=target,independent_check=proof,alternate_design=contrast,observations=example))
    save(OUT/'development.json',dict(
        provenance='Original prompts and disposable files, live session references, one local routing probe per prompt and Codex-authored demonstrations and checks. No hidden rationale, no raw user records or human preferences. The short alternatives are ideas for counterexamples only. The target reply is not evidence of actual file work. Confirm actions using the associated session evidence before teaching.',
        usage='Keep each family, observed traces and variants in development together. High-value contrasts include necessary versus needless work, ambiguity, revisions, and an answer format which prevents essential actions. Do not use these cases for fresh transfer scores. No weights changed.',
        primary_sha256=sha(OUT/'sessions.json'),cases=out))
if __name__=='__main__':build()
