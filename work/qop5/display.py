from common import *
from guide import MANUAL,group
from selector import get_plan
from projects import JOBS
from evaluate import EXPECTED
import transfer
TARGETS={
'07':'An exact 07:20 count is unavailable. Do not infer a reading from neighboring observations.',
'08':'Recognize that the number cannot be known from the prompt. No guess.',
'09':'Explain the vertical separator briefly in a sentence.',
'10':'Respect the revision to a friendly evening reminder. Both times must survive.',
'12':'Preserve both missing pieces, the Sunday handoff and a warm, short invitation.',
'16':'Juniper Gate by the red windmill. A real read of trail.md is required.',
'17':'Ask about the unrecorded print run and leave every file unmodified.'}
def build():
    review=read(OUT/'review.json')
    data=read(OUT/'sessions.json')
    verdicts={v['id']:v for v in read(OUT/'grades.json')}
    student={r['key']:r for r in read(OUT/'student-probe.json')['rows']}
    tasks={}
    for k,t in JOBS.items():
        views={}
        for a in 'ASM':
            row=data[k+a];v=verdicts[k+a].copy()
            actions=[]
            for x in row['trace']:
                if x['event']=='call':
                    args=x.get('args',{})
                    path=args.get('file_path',args.get('path',''))if isinstance(args,dict)else''
                    actions.append(str(round(x['observed_s'],1))+' s · '+x['name'].replace('mcp__local_workbench__','')+(' · '+path if path else ''))
            if row['question']:
                qs=[part for x in row['trace']if x.get('event')=='call'and x.get('name')=='ask_user_question'for part in x['args'].get('questions',[])]
                if qs:v['response']='\n'.join(q.get('question','')+'   '+' / '.join(e.get('label','')for e in q.get('options',[])) for q in qs)
            views[a]=dict(v,actions=actions,decisions=[x['shape'] for x in row['flags']['decisions']],changed=[s[2:]for s in row['changed_files']],note=review['notes'].get(k+a,''),reviewed=v['success'] and k+a not in review['invalid_passes'])
        info=student[k]
        tasks[k]=dict(family=t['family'],prompt=t['prompt'],files=t['files'],target=EXPECTED.get(k,TARGETS.get(k)),views=views,
            expected=group(MANUAL[k]),auto=group(get_plan(t['prompt'])),model=info['response'],probeTime=info['seconds'])
    late=read(OUT/'late-results.json')
    for r in late['records']:r['prompt']=transfer.TASKS[r['id']]['prompt']
    payload=enc(dict(tasks=tasks,late=late)).decode().replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    page=(HERE/'board.html').read_text(encoding='utf8').replace('__DATA__',payload)
    (OUT/'explorer.html').write_text(page,encoding='utf8')
if __name__=='__main__':build()
