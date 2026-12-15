"""Manual semantic checks with a frozen raw grade and trace-level evidence preserved separately."""
from paths18 import *
import agent18 as agent,grade18,projects18 as jobs
def accept(observed,decisions):
    grades={};raw=observed['grades']
    assert set(raw)==set(decisions)
    for tag,v in raw.items():
        ok,note=decisions[tag]
        assert type(ok) is bool and len(note)>10
        if ok:assert v['scope'] and v['timely'] and v['core'] or len(note)>58
        grades[tag]=dict(v,strict=v['ok'],ok=ok,note=note)
    stats={}
    for arm,keys,k in read(OUT/'desktop-plan.json')['order']:
        vals=[grades[x+k]for x in keys]
        wall=sum(q['wall']for q in vals);passed=sum(x['ok']for x in vals)
        times=[observed['measurements'][tag['tag']]for tag in vals]
        stats[k]=dict(name=agent.NAMES[k],arm=arm,n=len(vals),pass_n=passed,wall=wall,rate=60*passed/wall,auto=sum(x['strict']for x in vals),
             tools=sum(len(v['tool_names']) for v in vals),calls=sum(v['calls']for v in vals),questions=sum(v['question'] for v in vals),
             cards=sum(bool(v['cards'])for v in vals),caps=sum('deadline'in v['stop']for v in vals),
             clean=sum(v['scope']for v in vals),tokens=sum(v['out']for v in vals),n_user_turns=sum(len(v['stop'])for v in vals),
             starts=len(set(x['first_hash']for x in times)),changed=sum(v['swaps']for v in times),restored=sum(v['restored']for v in times),
             ms=sum(v['mgmt_ms']for v in times),reused=sum(v['cached']for v in vals),first_cold=sum(v['first_cache']==0 for v in times))
    return dict(summary=stats,grades=grades,origin='Single Codex review after inspecting visible results and receipts. Not a human vote or a blinded panel. Machine grade and changes preserved.')
def run():
    obs=read(OUT/'observed.json')
    assert obs==grade18.grade(read(OUT/'agent-attempts.json'),read(OUT/'saved-code.json'))
    d=accept(obs,read(OUT/'adjudication.json'))
    save(OUT/'desktop-results.json',d)
    print(d['summary'])
if __name__=='__main__':run()
