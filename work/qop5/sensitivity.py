"""Retain secondary interpretations separately from the frozen grade."""
from common import *
from projects import JOBS
from guide import MANUAL,group
from selector import get_plan
import itertools,statistics,finish,evaluate,score
def process(data):
    grades={i:evaluate.grade(r)for i,r in data.items()}
    ordinary=[];ambiguous=[]
    for k,t in JOBS.items():
        r=data[k+'A'];g=grades[k+'A'];plan=finish.requested(t['prompt'])
        # Retrospective only. A file result qualifies for this diagnostic only with verified source evidence.
        kind=plan.kind if not plan.file or g['evidence'] else 'open'
        x=finish.finish(r['final'],kind,'stop' if r['completed']else'length')
        alt=evaluate.grade(dict(r,final=x['text']))
        ordinary.append(dict(key=k,mode=x['mode'],reason=x['reason'],before=g['success'],after=alt['success']))
        for a,b in itertools.combinations('ASM',2):
            u=data[k+a];v=data[k+b]
            if u['calls'][0].get('normalized') and u['calls'][0].get('normalized')==v['calls'][0].get('normalized'):
                ambiguous.append(dict(key=k,pair=a+b,same_reply=u['final']==v['final'],
                     same_outcome=grades[k+a]['success']==grades[k+b]['success'],
                     same_tools=[e['name']for e in u['trace']if e['event']=='call']==[e['name']for e in v['trace']if e['event']=='call'],
                     same_first_bytes=u['calls'][0]['sha256']==v['calls'][0]['sha256']))
    groups={}
    for a in 'ASM':
        eligible=[g for g in grades.values()if g['arm']==a and g['category']=='structured']
        openjobs=[g for g in grades.values()if g['arm']==a and g['category']=='open']
        groups[a]=dict(typed_contract=sum(e['success'] for e in eligible),opening_only=sum(e['opening']and e['scope']and e['evidence']and e['finished']and e['timely'] for e in eligible),
           open_pass=sum(e['success']for e in openjobs),complete_on_time=sum(e['finished']and e['timely']for e in grades.values()if e['arm']==a),
           typed_tools=sum(e['tool_calls']for e in eligible),open_tools=sum(e['tool_calls']for e in openjobs))
    return dict(analysis='After scoring, compare a correct first line with acceptance of the full reply on typed tasks only. Do not credit an opening line as a completed job. Pair first requests by experiment-specific normalized digest, which masks the workspace ID. Literal prompts may differ. Later tool histories and hidden cache placement can also differ.',
         by_arm=groups,
         control_pairs=dict(total=len(ambiguous),same_reply=sum(v['same_reply']for v in ambiguous),
            same_graded_outcome=sum(v['same_outcome']for v in ambiguous),same_tool_sequence=sum(v['same_tools']for v in ambiguous),
            same_wire=sum(v['same_first_bytes']for v in ambiguous),pairs=ambiguous),
         late_replay=dict(limits='Retrospective calculation using previous replies and verified file evidence. No live requests counted or proposed speed savings.',before=sum(v['before']for v in ordinary),after=sum(v['after']for v in ordinary),records=ordinary))
def smoke():
    d=score.cases('smoke')
    a=d['duplicate'];b=d['15S'];c=d['13S']
    for r in [a,b,c]:assert r['mode']=='scripted' and r['engine_events_in_interval']==0
    out=dict(duplicate=evaluate.grade(a),successful_edit=evaluate.grade(b),read=evaluate.grade(c),
        result='A repeated synthetic call ID returned an error. The frozen selector originally interpreted the error string as evidence. Before all live trials the shared adapter was amended to keep the task open on explicit errors. The negative and positive controls below used scripted responses on a real isolated agent. These are not student responses.',
        duplicate_states=a['flags']['decisions'],edit_states=b['flags']['decisions'],read_states=c['flags']['decisions'])
    assert out['duplicate_states'][-1]['shape']=='open' and out['edit_states'][-1]['shape']=='pipe2'
    save(OUT/'scripted.json',out)
if __name__=='__main__':
    smoke()
    if (OUT/'sessions.json').exists():
        out=process(read(OUT/'sessions.json'))
        save(OUT/'sensitivity.json',out)
        print(out['by_arm'],{k:v for k,v in out['control_pairs'].items()if k!='pairs'})
        print(out['late_replay']['before'],out['late_replay']['after'])
