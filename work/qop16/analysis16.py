"""Summaries from the native measurements and independently normalized answers."""
from paths16 import *
import outcomes16 as score
def relative(x):
    v={k:s for k,s in zip(x['ids'],x['scores'])}
    a,b=x['labels'];return v[a]-v[b]
def token_results():
    import math
    bank=read(OUT/'transfer-inputs.json')
    rows={};res={}
    for tag in ['noop','learned','direction']:
        logs=read(OUT/'measures.json')['probe-transfer'][tag]['logits']
        assert [r['id']for r in logs]==[t['id']for t in bank]
        r={}
        for t,y in zip(bank,logs):
            val=relative(y)
            r[t['id']]=dict(delta=val,win=val>0,top=y['best']==y['labels'][0],loss=math.log1p(math.exp(-val)),best=y['best'],kind=t['kind'],pair=t['pair'])
        rows[tag]=r
        res[tag]={}
        for k in ['transfer','format','retention']:
            cur=[t['id']for t in bank if t['split']==k]
            z=[r[j]for j in cur]
            res[tag][k]=dict(n=len(cur),wins=sum(t['win']for t in z),top=sum(t['top']for t in z),
              flipped=[id for id in cur if r[id]['win']!=rows['noop'][id]['win']],wrong_new=[id for id in cur if rows['noop'][id]['win'] and not r[id]['win']],
              rank_loss=statistics.mean(x['loss']for x in z),fraction=statistics.mean(x['win']for x in z))
    return dict(rows=rows,table=res)
def leading(s):
    clean=s.strip().lstrip(' *_'+chr(96)+'#').strip()
    match=re.match(r'([0-9]+|[AB])(?=$|[\s,.:;!_*()—-])',clean)
    return match[1] if match else None
def view(prefix):
    bank={v['id']:v for v in read(OUT/'transfer-inputs.json')}
    pairs={k:q for k,q in bank.items()if q['split']=='transfer'}
    stats=score.summarize(prefix);tables={}
    for m in score.MODES:
        rr=read(OUT/(prefix+'-'+m+'.json'));outputs={r['id']:r for r in rr['rows'][1:]}
        tab={}
        for kind in ('quantity','decision'):
            tab[kind]={}
            for h in (0,1):
                ids=[k for k,q in pairs.items()if q['kind']==kind and q['side']==h]
                tab[kind][str(h)]=dict(n=len(ids),ok=sum(stats['matrix'][m][k]['ok']for k in ids),
                    lead=sum(leading(outputs[k]['text'])==bank[k]['target']for k in ids),
                    lead_stopped=sum(leading(outputs[k]['text'])==bank[k]['target'] and outputs[k]['stop']=='stop'for k in ids),
                    lead_wrong=sum(leading(outputs[k]['text']) not in (bank[k]['target'],None)for k in ids))
        total=sum(q['lead']for group in tab.values()for q in group.values())
        stopped=sum(q['lead_stopped']for group in tab.values()for q in group.values())
        tables[m]=dict(details=tab,slots=rr['config']['slots'],leading=total,stopped_leading=stopped)
    stats['reading']=tables
    return stats
def logs():
    packs={}
    folders=dict(pilots=['instrumented','disabled'],learning=['base'],development=['noop','late','contrast','inside','together'],
       **{'probe-transfer':['noop','learned','direction']},binding=['noop'])
    for arm,dirs in folders.items():
        packs[arm]={}
        base=H/'runs'/arm
        for tag in dirs:
            p=base/tag;receipt=read(p/'receipt.json')
            assert all(sha(p/k)==v for k,v in receipt['files'].items())
            rows=[json.loads(line)for line in (p/'logits.jsonl').read_bytes().splitlines()]
            packs[arm][tag]=dict(logits=rows,receipt=receipt)
    save(OUT/'measures.json',packs)
    life={k:{s:read(H/'runs'/k/(s+'.json'))for s in ('before','restored')}for k in [*folders,'generation','fixed']}
    save(OUT/'lifecycle.json',life)
def run():
    logs()
    save(OUT/'token-results.json',token_results())
    for key in ('answers','fixed'):
        data=view(key)
        save(OUT/(key+'-results.json'),data)
        for mode,x in data['table'].items():
            y=x['transfer']
            print(key,mode,y['correct'],y['both'],data['reading'][mode]['leading'],x['format']['correct'],x['retention']['correct'])
        print(key,data['gates'])
if __name__=='__main__':run()
