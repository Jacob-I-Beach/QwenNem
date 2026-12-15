"""Post-hoc checks of the public checker and first-line shortcut. Source-derived. Does not change primary scores."""
from tasks import *
import sys
sys.path.insert(0,str(HERE))
import grade
from checks import clean,fields,integral,verify
from certify import schedule,overlap
import test_certify,csv,io,re
def checked(t,answer):
    v=fields(answer)
    if t['key']=='studio':
        rows=list(csv.DictReader(io.StringIO(t['files']['sets.csv'])))
        data=[(r['id'],int(r['start']),int(r['end']),int(r['fee']))for r in rows]
        # Supplied from the task instructions, not inferred by a language model.
        ids,total=v
        return schedule(data,3,12,([s.strip()for s in ids.split(',')],integral(total)))
    if t['key']=='timelog':
        pairs=[(int(a),int(b))for a,b in re.findall(r'\[(\d+),(\d+)\)',t['prompt'])]
        assert len(pairs)==6
        correct=overlap(pairs[:3],pairs[3:])
        return dict(decision='correct' if tuple(map(integral,v))==correct else 'wrong overlap',witness=correct)
    raise ValueError()
def build():
    answers=read(OUT/'requests.json')
    scored={x['id']:x for x in read(OUT/'attempts.json')}
    revised=[]
    for r in answers:
        if r['key'] not in ('studio','timelog') or r['check']['status']!='pass':continue
        id=f'{r["block"]}-{r["index"]:02d}'
        q=checked(JOBS[r['key']],r['answer'])
        correct=scored[id]['success']
        assert correct==(q['decision']in ('optimal','correct'))
        revised.append(dict(id=id,key=r['key'],earlier='pass',checked=q,original_pass=correct,returned=r['answer']))
    conflicts=[]
    for r in answers:
        k=r['key']
        if JOBS[k]['mode'] not in ('line','count'):continue
        a=r['answer'].strip().splitlines()
        if len(a)<2:continue
        if '|' not in a[0]:continue
        first=clean(a[0]);last=clean(a[-1])
        conflicts.append(dict(mode=r['mode'],k=r['k'],key=k,first=first[:100],last=last[:100],
          first_matches=grade.score(JOBS[k],first,'stop'),last_matches=grade.score(JOBS[k],last,'stop'),
          stopped=r['finish']=='stop'))
    audit=test_certify.run()
    save(OUT/'validator-audit.json',dict(scope='Two local contracts only. A supplied exact contract and complete data are required. The schedule solver uses dynamic programming. A time sweep counts exclusive and shared duration. Public-check passes were rechecked after the trial. These are software candidates, not additional student passes.',tests=audit,rechecks=revised,
         initial_only='A diagnostic reads the first and last lines of multi-line, delimited replies in all conditions. A useful substring does not authorize showing or committing a response.',opening_lines=conflicts))
    print('Public passes independently rechecked',len(revised),'false accepts',[(a['id'],a['key'])for a in revised if not a['original_pass']])
    print('Multiple lines with delimited opening',len(conflicts),'opening wrong',sum(not x['first_matches']for x in conflicts))
if __name__=='__main__':build()
