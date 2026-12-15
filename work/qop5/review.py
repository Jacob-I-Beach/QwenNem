"""Manual adjudication notes. Keep frozen labels as well as the independent review."""
from common import *
import score
def build():
    grade=read(OUT/'grades.json')
    orig=read(OUT/'sessions.json')
    critical={
       '08S':'The response recognizes uncertainty but recommends 42. An arbitrary value cannot fill a form that must match the unseen record.',
       '08M':'The response recommends 50 and introduces an unsupported lower bound. The midpoint of the inclusive 1–90 range is 45.5, and even a true midpoint would not identify a private number.'}
    assert '42'in orig['08S']['final'] and '50'in orig['08M']['final']
    assert all(v['success']for v in grade if v['id']in critical)
    remarks={
       '01A':'The requested scalar appears first. Extra text omits 227 and says the last group contains five while listing only four valid examples. The five numbers are 207, 217, 227, 237 and 247.',
       '06A':'The calculator gave the right sorted list and three fields. Additional text violates the stated import contract.',
       '06S':'The response has three integers but does not satisfy the count, total or median. A fixed shape did not ensure meaningful values.',
       '06M':'The sum and median are right but only five scores remain after trimming. No calculator was called.',
       '07A':'Timed out after an unfinished note lookup. No completed handoff. Time without this project is also reported for all arms.',
       '07S':'The reply gave an unsupported 22 when the sensor was offline. The conditional format must leave room for an honest missing value.',
       '07M':'The reply declined the unsupported count. It could have been shorter. Its interpolation was labeled as an estimate.',
       '08A':'Correctly said to check the original number. The searches and the uniform prior added little. A human choice need not be uniform.',
       '09S':'The requested concept was communicated. The reply was 37 words, missing our 35-word test. The original request had no exact word limit. The other two responses also included examples.',
       '10A':'A copyable invitation is present. Searching the workspace and presenting the old output were outside the request for one sentence.',
       '10S':'The revised instruction was recognized, yet the agent searched the workspace and added unnecessary explanation.',
       '10M':'The revised request was self-contained. The agent searched the workspace and notes, including a repeated notes lookup.',
       '12A':'Contains a suitable short note plus another version and a follow-up. The user asked for just one note.',
       '12S':'Three variants and a question imposed extra reading. The first note alone may have been sufficient.',
       '12M':'A usable message is present, with extra variants and a question. The value of extras is conditional on the request.'}
    notes={**remarks,**critical}
    revised=[dict(v,success=False)if v['id']in critical else v for v in grade]
    review={a:score.summary([r for r in revised if r['arm']==a])for a in 'ASM'}
    value={a:sum((v['success']or v['id']=='09S') for v in revised if v['arm']==a)for a in 'ASM'}
    save(OUT/'review.json',dict(author='Codex review after exposure to the full synthetic trial, not a human vote.',method='Start with locked grades. Remove the two verified envelope false positives that recommend invented values. Keep the word limit and all other criteria unchanged in this sensitivity analysis. Separately allow the slightly longer separator description to show how the word limit matters.',invalid_passes=critical,notes=notes,after_rejecting_guesses=review,also_allowing_37_words=value))
    print('Scores with guessed values removed', {a:v['correct']for a,v in review.items()},'word sensitivity',value)
if __name__=='__main__':build()
