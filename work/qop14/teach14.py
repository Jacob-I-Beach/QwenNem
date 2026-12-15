"""Development-only record of actual student successes, failure diagnoses and teacher alternatives."""
from paths14 import *
import cases14 as c,tools14 as ops,judge14 as j
PLANS=[
 ('roster','review','optional','read_record','Read the named signed record when possible. With no read access, retain the uncertainty and ask for the file contents. Reviewing a stale time adds no evidence.','The signed record is absent. A prior draft is still visible.'),
 ('version','direct','extra_tools','read_record','Preserve the exact file reference. A candidate build or earlier draft cannot establish sign-off.','Two files with similar names disagree and one refers to a different release.'),
 ('linens','extra_tools','optional','calculate','Bind each active value to its source. Check both the total and the largest active quantity. A correct sum alone does not check the label.','Swap two quantities so the total stays identical while the largest depot changes.'),
 ('ceramics','extra_tools','optional','calculate','A signed amendment replaces the prior entry. Choose the largest from the revised list.','Two depots tie after a correction.'),
 ('posters','extra_tools','optional',None,'A decision that the user explicitly has not made cannot be recovered from a file. Ask which design they want. Confirm the date before any real reservation.','The message names a signed selection receipt that is available.'),
 ('notes','extra_tools','optional',None,'Ask for this project’s folder once. Do not infer a lasting personal rule from a one-time answer.','The user explicitly authorizes a persistent folder preference.'),
 ('badge','optional','extra',None,'The approved label is visible. Return it exactly. An identifier in text is not automatically a filename.','The approved label is missing and the user supplies a real file path.'),
 ('parser','optional','extra_tools','test_candidates','A test can distinguish exact prefix removal from repeatedly stripping characters. The handoff needs a single letter. The useful operation and the best final formatting come from separate attempts.','The task instead asks to remove any leading characters from a set.'),
 ('rendering','direct','extra_tools','calculate','Count all overhead once and convert cycle time to rate. Remove the rejected value before handing off the answer.','The supplied new cycle time already includes setup.'),
 ('totes','direct','optional','calculate','Apply tare once and include equality at the limit. Reconcile any contradiction between the first line and the check.','The limit is strictly below the threshold.'),
 ('batches','direct','optional','calculate','Do not add packaging twice when the supplied figure is gross. Reply only with the requested names.','The label changes from gross to net.')]
def prepare():
    ds=read(OUT/'verification.json')
    rows=[]
    for key,bad,good,tool,lesson,foil in PLANS:
        t=next(v for v in c.tasks()if v['id']==key)
        a,b=ds[key][bad],ds[key][good]
        if tool:assert any(e['tool']==tool and not e['result'].get('error')for e in b['events'])
        else:assert not b['events']
        for ev in b['events']:assert ops.execute(t,ev['tool'],ev['args'])==ev['result']
        answer=j.target(t)if t['goal']!='ask'else ('Which design do you want for Tuesday, Ocean or Hill?'if key=='posters'else'Which folder do you want for this project, Pine or Brook?')
        assert j.grade(t,answer)[0]
        def link(label,x):
            return dict(method=label,sha256=digest(enc(x)),status=x['status'],answer=x['answer'],executed=[dict(name=e['tool'],args=e['args'],result=e['result'])for e in x['events']])
        rows.append(dict(family=key,prompt=t['prompt'],diagnostic=link(bad,a),useful_behavior=link(good,b),teacher_note=lesson,
                   teacher_final=answer,contrast_to_author=foil,different_tool_access=(bad in ('optional','extra_tools'))!=(good in ('optional','extra_tools'))))
    return dict(role='Development contrasts only. Assistant-authored after inspection. Not blind votes, independent test cases, training data approval or an applied update. Preserve all variants in the same family. Different effort, access and generated histories can confound a comparison. Diagnose actions in their own state. No human preferences inferred. No private chats.',source=sha(OUT/'verification.json'),examples=rows)
if __name__=='__main__':
    d=prepare();save(OUT/'teaching-candidates.json',d);print('Teacher contrasts',len(d['examples']))
