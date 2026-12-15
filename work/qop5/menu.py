"""Factorial diagnostic after the primary probe. Same 18 prompts, no evidence or files."""
from projects import *
from guide import MANUAL,group
from classify import payload,KINDS
import time,requests,random,statistics,collections
SHORT={'N':'N','R':'R','W':'W'}
WORDS={'N':'none','R':'read','W':'write'}
ARMS=['letter-first','letter-last','word-first','word-last']
def variant(text,arm):
    q=payload(text)
    if arm=='letter-first':return q
    intro,tail=q['messages'][0]['content'].split('Output the letter, one space')
    labels=WORDS if arm.startswith('word')else SHORT
    if labels==WORDS:
        intro=intro.replace('with R or W. N means','with read or write. none means')
    start='the letter' if labels is SHORT else 'the action word'
    q['messages'][0]['content']=intro+'Output '+(start+', one space and exactly one menu name.' if arm.endswith('first')else 'exactly one menu name, one space and '+start+'.')
    m='('+' | '.join('"'+k+'"'for k in KINDS)+')'
    a='[NRW]'if labels is SHORT else '("none" | "read" | "write")'
    q['grammar']='root ::= '+(' " " '.join((a,m)if arm.endswith('first')else (m,a)))+'\n'
    return q
def parse(text,arm):
    words=text.strip().split()
    if arm.endswith('last'):words.reverse()
    v={s:k for k,s in (WORDS if arm.startswith('word')else SHORT).items()}
    assert len(words)==2 and words[1] in KINDS and words[0] in v
    return v[words[0]]+' '+words[1]
def lock():
    script=sha(HERE/'menu.py')
    p=OUT/'menu-protocol.json'
    order=[(k,a)for k in JOBS for a in ARMS];random.Random(8921).shuffle(order)
    spec=dict(stage='Exploratory routing probe after the student overselected the letter R. Same exposed prompts and greedy decoding. Vary short letters versus descriptive words and whether the stage comes before or after the type. Reissue the original condition. These are selection measurements only. The pressure to choose a label can affect behavior.',
       order=[list(x)for x in order],script=script,original=sha(OUT/'student-probe.json'),instruction='Score exact pair, requested type, tool precondition and count of read responses. The menu defines open as N open even if the underlying job also requires a file. Report that limitation.')
    if p.exists():
        x=read(p);x.pop('created');assert x==spec
    else:save(p,dict(spec,created=utc()))
    return order
def run():
    import desktop as d
    order=lock();d.freeze()
    with requests.Session() as s:
        s.trust_env=False
        for i,(k,a) in enumerate(order):
            f=HERE/'menu-runs'/(k+'-'+a+'.json')
            if f.exists():continue
            d.check_resources();pos=d.LEDGER.stat().st_size
            q=variant(JOBS[k]['prompt'],a);started=time.perf_counter()
            r=s.post('http://127.0.0.1:8097/v1/chat/completions',json=q,timeout=60)
            dt=time.perf_counter()-started;r.raise_for_status();result=r.json();choice=result['choices'][0]
            assert choice['finish_reason']=='stop' and not choice['message'].get('reasoning_content')
            raw=choice['message']['content']
            with d.LEDGER.open('rb')as log:
                log.seek(pos);entries=[json.loads(x)for x in log if x.strip()]
            assert len(entries)==1 and entries[0]['completion_tokens']==result['usage']['completion_tokens']
            save(f,dict(arm=a,key=k,id=i,payload_hash=digest(enc(q)),answer=raw,selected=parse(raw,a),expected=group(MANUAL[k]),seconds=round(dt,6),usage=result['usage']))
            if (i+1)%12==0:print(i+1,'menu calls verified',flush=True)
    assert d.n.idle()
    print('LAST GPU CALL COMPLETED',utc(),flush=True)
def summarize():
    rows=[read(HERE/'menu-runs'/(k+'-'+a+'.json'))for k,a in lock()]
    tables={}
    for a in ARMS:
        sub=[x for x in rows if x['arm']==a]
        assert len(sub)==18
        tables[a]=dict(exact=sum(x['selected']==x['expected']for x in sub),type_only=sum(x['selected'][2:]==x['expected'][2:]for x in sub),
          status_only=sum(x['selected'][0]==x['expected'][0]for x in sub),
          statuses=dict(collections.Counter(x['selected'][0]for x in sub)),
          failures={x['key']:x['selected']for x in sub if x['selected']!=x['expected']},
          seconds=round(sum(x['seconds']for x in sub),2))
    save(OUT/'menu-results.json',dict(summary=tables,records=rows))
    print(json.dumps(tables,indent=2))
if __name__=='__main__':
    import sys
    if sys.argv[1]=='freeze':print('Frozen',len(lock()))
    if sys.argv[1]=='run':run();summarize()
    if sys.argv[1]=='read':summarize()
