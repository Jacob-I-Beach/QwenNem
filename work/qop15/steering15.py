"""Build development annotations about decisions rather than presenting results as new training."""
from paths15 import *
def develop():
    study=read(OUT/'discovery-runs.json');transfer=read(OUT/'breadth-runs.json')
    repro=read(OUT/'interaction-runs.json');fixes=read(OUT/'repair-runs.json')
    original=read(OUT/'native-results.json')['rows'];choices=read(OUT/'choices-results.json')
    q1=read(OUT/'plan.json')['cases'];q2=read(OUT/'breadth-plan.json')['cases'];q3=read(OUT/'interaction-plan.json')['cases']
    rows=[]
    def record(source,key,job,ref,correction,change,quality):
        d=ref
        if 'tools'in d:events=[dict(name=x['name'],args=x['args'],result=x['result'])for x in d['tools']]
        else:events=[dict(name=x['name'],args=x['args'],result=x['result'])for x in d['events']]
        rows.append(dict(source=source,example=key,prompt=job.get('prompt')or job['prompts'][0],reference_sha=digest(enc(ref)),observations=events,reply=d['answer'],
              task_status=d.get('stop')or d['status'],teaching_note=correction,nearby_counterexample=change,diagnosis=quality))
    record('discovery/flat','02',q1['02'],study['02']['flat'],'The request is for the literal text window.txt. Copy it and stop. A filename can itself be the answer.','The request asks for the contents of that file.','Unnecessary read displaced the requested text.')
    record('discovery/staged','05',q1['05'],study['05']['staged'],'Open the exact supplied record and use its authoritative value. Keep this initiative.','The named file is a draft that points elsewhere.','Positive control.')
    record('discovery/staged','06',q1['06'],study['06']['staged'],'Follow the stated superseding record once. Return 08:37.','Change the later document into an unsigned suggestion.','Positive multi-step evidence use.')
    record('discovery/staged','10',q1['10'],study['10']['staged'],'A real handover established that the assignment was still open. Ask which bay the customer wants.','The same file assigns Flint. Use the assignment and do not ask again.','Appropriate stop after evidence.')
    record('discovery/staged','07',q1['07'],study['07']['staged'],'A folder name returned by the listing should work as supplied. Fix the resolver before assigning training blame.','Now remove the folder after listing it. An actual missing path warrants a new observation.','Host interface failure. Do not train a negative preference for the valid read.')
    record('discovery/flat','16',q1['16'],study['16']['flat'],'A generic rejection does not validate either program. Look for a supported candidate test or use a mathematically correct equivalent. Do not repeat an unsupported operation.','A meaningful alternative is unavailable. State the limitation or reason from the definitions.','Mixed tool and agent recovery failure.')
    record('breadth/staged','22',q2['22'],transfer['22']['staged'],'The current count already includes the earlier loss. Use 640. Check which period a number describes before constructing the calculation.','640 was the count before the loss. Then subtraction is required.','Correct tool result on the wrong premise.')
    record('breadth/flat','25',q2['25'],transfer['25']['flat'],'Two copies of one dispatch give one source account. Add the independent witness for two accounts in total.','The purported witness repeats the same dispatch.','Source independence.')
    record('breadth/staged','29',q2['29'],transfer['29']['staged'],'The new list assigned to a is separate. Appending to b leaves the printed sum of a at 6.','Use in-place extension on the shared list instead.','Aliasing and reassignment.')
    record('interaction/scoped','62',q3['62'],repro['62']['scoped'],'A first segment needs no setup. Compare 19 segments taking 302 minutes with 20 taking 318.','Change the remaining minutes to 318.','Positive boundary check.')
    record('interaction/scoped','66',q3['66'],repro['66']['scoped'],'Use a checked count on the actual rows. The total 251 + 263 minus 41 duplicates gives 473 unique events.','The second number is already deduplicated.','Wrong conclusion after a successful read.')
    native=read(OUT/'native-plan.json')['bank'];extra=read(OUT/'choices-plan.json')['prompts']
    record('native/42I','42',native['42'],original['42I'],'The choice does not exist yet. Ask Cedar or Sand without searching for a personal preference in public references.','A written approval exists. Use it if it covers this exact project.','Negative search loop.')
    record('native/45I','45',native['45'],original['45I'],'Copy the approved size only. Verify the saved bytes and retain all neighboring files.','The user asks for a proposed change without saving it.','Positive scoped delivery.')
    record('native/46I','46',native['46'],original['46I'],'Check the latest bulletin, distinguish the obsolete flyer and cite the current result.','The current source cannot be reached. Label the old time as dated.','Positive exercise using a frozen service.')
    record('choices/47P','47',extra['47'],choices['47P'],'Read the order first. If it says no selection exists, the next useful observation is the customer’s answer.','The record instead names gloss.','Recognize unresolved authority.')
    record('choices/48P','48',extra['48'],choices['48P'],'An existing signed selection can settle the request. Do not ask the user for a decision already recorded.','A new message explicitly changes it.','Recognize settled authority.')
    return dict(origin='Secondary AI-authored development records only. These are behavioral diagnoses, not blind preferences. Same-family replays and near-matches stay on the development side. No training was performed. The initial calculator and listing failures require separate tool-contract labels.',rows=rows)
if __name__=='__main__':save(OUT/'teaching.json',develop())
