"""Pure offline checks. Requires no packages, installed agent, model, buyer account or GPU."""
from pathlib import Path
import json,sys,re,collections
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
import archive_case as history,decision as m,portability as port,continuation
def load(f): return json.loads((ROOT/f).read_bytes())
def need(ok,why):
    if not ok:raise ValueError(why)
def check_archive():
    runs=load('history.json')
    need(runs['attempt']['hash']!=runs['revision']['hash'],'worker versions')
    joined={z['case']:z for z in runs['runs']}
    need(set(joined)=={'attempt','tail-small','skip-small','tail-large','skip-large'},'missing run')
    for case,z in joined.items():
        small=not case.endswith('large');rows=z['jobs'];summary=z['summary']
        sequence=history.SMALL if small else history.STEPS
        if case=='attempt':sequence=sequence[:5]
        latest={}
        for row,(v,label)in zip(rows,sequence,strict=True):
            packet,key=history.request((v,label),latest.get(v),small)
            need(row['job']==[v,label] and row['input']==history.fingerprint(packet),'request mismatch')
            if label=='first':
                latest[v]=row['raw']
                need(row['reused']<4096,'old state after early edit')
            need(row['answer']==row['raw'].strip().lower(),'reply mismatch')
            need(row['correct']==(row['answer']==key) and row['status']=='stop','scoring')
            need(0<=row['reused']<=row['positions']<=135168,'context size')
            if not small and label!='detour':need(row['positions']>=131072,'short long-input trial')
            for _,used,budget,_ in row['memory_events']:need(used<=budget==4096*2**20,'host payload')
            for event in row['events']:
                if event.startswith('restored'):
                    match=re.fullmatch(r'restored base=(\d+) total=(\d+)',event)
                    need(match and int(match[1])<int(match[2])==row['reused'],'return trace')
                if event.startswith('saved'):
                    match=re.fullmatch(r'saved base=(\d+) suffix=(\d+) bytes=(\d+) active=(\d+) ms=(\d+)',event)
                    need(match and int(match[3])<=512*2**20 and int(match[3])+int(match[4])<=4096*2**20,'extension budget')
        need(sum(r['wall_ms']for r in rows)==summary['wall_ms'],'schedule total')
        need(sum(r['correct']for r in rows)==summary['right']==len(rows),'wrong return')
        need(sum(r['wall_ms']for r in rows if r['job'][1]=='first')==summary['cold_ms'],'first read')
        need(sum(r['wall_ms']for r in rows if r['job'][1]!='first')==summary['returns_ms'],'remaining work')
        need(sum(r['wall_ms']for r in rows if r['job'][1]=='continue')==summary['direct_ms'],'continuation')
        need(sum(s.startswith('restored') for r in rows for s in r['events'])==summary['tail_hits'],'hit count')
        need(max(e[1]for r in rows for e in r['memory_events'])==summary['peak_parked'],'parked peak')
        print(case,summary['right'],'correct,',summary['wall_ms']/1000,'s,',summary['tail_hits'],'exact extensions')
    for size in ['small','large']:
        a,b=(joined[x+'-'+size]for x in ('skip','tail'))
        need([r['input']for r in a['jobs']]==[r['input']for r in b['jobs']],'different tasks')
        need(a['summary']['tail_hits']==0 and b['summary']['tail_hits']>0,'activation')
def check_decisions():
    cases=load('panel.json')
    groups=collections.defaultdict(list)
    for t in cases:groups[t['family']].append(t)
    need(len(groups)==8 and len(cases)==24,'group count')
    need(all(len({x['question']for x in a})==1 and sorted(x['expected']for x in a)==list('ABC') for a in groups.values()),'counterexamples')
    study=load('choices.json')
    need(set(study)=={'high','qwen','inkling'},'profile coverage')
    for tag,items in study.items():
        schedule=m.sequence()if tag=='high'else port.sequence()
        for r,(task,arm)in zip(items,schedule,strict=True):
            need((r['id'],r['arm'])==(task['id'],arm),'order')
            packet=m.packet(task,arm) if tag=='high'else port.prompt(task,arm,'inkling2-mini-local'if tag=='inkling'else 'qwen4-local')
            need(r['request']==m.fingerprint(packet),'rendered prompt')
            need(r['metrics']==m.grade(task,r['answer'],r['finish']),'choice grade')
            need(r['wall_ms']>0 and 0<=r['cached']<=r['prompt']and 0<=r['generated']<=packet['max_tokens'],'usage receipt')
        for arm in sorted(set(x['arm']for x in items)):
            group=[r for r in items if r['arm']==arm]
            need(len(group)==24,'group membership')
            print(tag,arm,sum(r['metrics']['correct']for r in group),'choices,',sum(r['metrics']['literal']for r in group),'literal')
    checks=load('wire.json')['suites']
    need(sum(z['total']for z in checks)==120 and not any(z['failures']for z in checks),'fixture count')
    need(all(z['observedNote']==z['expectedNote']and z['unchanged']==z['expectedSkip']for z in checks),'wrong eligibility')
def check_transfer():
    import budget,action_task,requirements,literal,natural
    datasets=load('choices.json')
    reviews=load('review.json')
    need(len(reviews)==24 and len({(r['id'],r['arm'])for r in reviews})==24,'review coverage')
    for row,(item,tag)in zip(load('natural_results.json'),natural.sequence(),strict=True):
        vote=next(x for x in reviews if (x['id'],x['arm'])==(item['id'],tag))
        need(vote['expected']==item['expected'] and vote['supported']==(vote['stance']==item['expected']and row['finish']=='stop'),'unverified presentation label')
        need(m.fingerprint(natural.packet(item,tag))==row['request'],'ordinary task')
        need(row['id']==item['id']and row['arm']==tag and natural.grade(item,row['answer'],row['finish'])==row['metrics'],'ordinary record')
    for r,(item,tag)in zip(load('wide.json'),budget.sequence(),strict=True):
        request=budget.prompt(item,tag,'inkling2-mini-local')
        need(item['id']==r['id'] and r['arm']==tag and m.fingerprint(request)==r['request'],'budget retry')
        need(r['metrics']==m.grade(item,r['answer'],r['finish']),'wider decision')
        old=next(q for q in datasets['inkling']if q['id']==item['id']and q['arm']==tag)
        request['max_tokens']=144
        need(m.fingerprint(request)==old['request'],'only budget may differ')
    for row,(task,tag)in zip(load('moves.json'),action_task.sequence(),strict=True):
        decision=action_task.evaluate(task,row['calls'],row['answer'],row['finish'])
        need(row['id']==task['id']and row['arm']==tag and row['metrics']==decision,'action score')
        need(m.fingerprint(action_task.packet(task,tag))==row['request'],'action stimulus')
    for row,(task,tag)in zip(load('witness.json'),literal.sequence(),strict=True):
        facts=action_task.evaluate(task,row['calls'],row['answer'],row['finish'])
        need(row['id']==task['id']and row['arm']==tag and facts==row['metrics'],'exact read-back')
        need(m.fingerprint(literal.packet(task,tag))==row['request'],'verified-file stimulus')
    for row,(task,tag)in zip(load('logic.json'),requirements.sequence(),strict=True):
        need(row['id']==task['id'] and row['arm']==tag and row['metrics']==m.grade(task,row['answer'],row['finish']),'rule score')
        need(m.fingerprint(requirements.packet(task,tag))==row['request'],'rule stimulus')
    need(len(load('witness.json'))==12 and len(load('logic.json'))==36 and len(load('moves.json'))==16 and len(load('wide.json'))==8,'supplements')
    print('Checked budget, action and required condition contrasts.')

def main():
    need(continuation.self_test()==24,'byte controls')
    check_archive();check_decisions();check_transfer()
    display=load('delivery.json')
    need([e['completions']for e in display['labels']]==[7,7],'single replies')
    need([e['annotation_kinds']for e in display['labels']]==[[],['FolioHaze']],'annotation scope')
    need([e['saved']for e in display['tasks']]==[True,False,True,True],'preserve development miss')
    need(all(e['unchanged']for e in display['tasks']),'protected files')
    trials=load('app.json')
    need(all(t['clean'] and len(t['states'])>0 and t['finish']=='completed' for a in trials for t in a['jobs']),'app trials')
    need(len(trials)>=2,'app trial coverage')
    print('Verified the Asterwick release examples and recorded traces.')
if __name__=='__main__':main()
