"""Paired analysis of the frozen local width study. No model calls."""
import sys,math,json,csv,statistics
from pilot import *
def metrics(rows):
    n=len(rows);dt=sum(x['wall_s'] for x in rows);gt=sum(x['timings']['predicted_ms']for x in rows)/1000
    pref=sum(x['timings']['prompt_ms']for x in rows)/1000
    words=sum(x['trace']['count'] for x in rows)
    exact=sum(v['grade']['exact']for v in rows)
    other=sum(v['grade']['content']for v in rows)
    passing={v['key'] for v in rows if v['grade']['exact']}
    pairs_ok=sum(all(v+s in passing for s in ('a','b')) for v in {r['key'][:-1] for r in rows})
    return dict(n=n,strict=exact,content=other,correct_families=pairs_ok,wall_s=round(dt,3),
        median_s=round(statistics.median(x['wall_s']for x in rows),3),per_min=round(exact*60/dt,3),tokens=words,
        prefill_s=round(pref,3),decode_s=round(gt,3),decode_tps=round(words/gt,3),
        capped=sum(x['finish']=='length'for x in rows),
        mean_weight_sum=round(sum(x['trace']['weight_sum_avg']*x['trace']['validated_rows']for x in rows)/sum(x['trace']['validated_rows']for x in rows),6),
        exact_misses=sorted(set(ORDER)-passing))
def audit(folder):
    lock()
    allrows=[];summary={};anchors=[]
    for arm in ARMS:
        k,cal=parameters(arm)
        folder0=folder/arm
        if not (folder0/'observations.json').is_file():continue
        x=read(folder0/'observations.json')
        if len(x)!=21:continue
        assert [y['key']for y in x]==['anchor',*ORDER]
        usage=[json.loads(t) for t in (folder0/'usage.json').read_text(encoding='utf8').splitlines() if t.strip()]
        assert len(usage)==22
        anchors.append(x[0])
        assert read(folder0/'slots.json')[-1]['expert_slots']==630
        for row,u in zip(x,usage[1:],strict=True):
            case=row['key'];y=row['timings'];assert sha(EXE)==read(DEST/'build.json')['binary_sha256']
            assert not u['cached_tokens'] and not y['cache_n']
            assert u['prompt_tokens']==y['prompt_n'] and u['completion_tokens']==y['predicted_n']==row['trace']['count']
            assert abs(u['decode_ms']-y['predicted_ms'])<.005
            assert u['finish']==row['finish']
            assert digest(compact(request(case)).encode())==row['request_sha256']
            if case!='anchor':
                assert grade(case,row['answer'],row['finish'])==row['grade']
                allrows.append(row)
            assert row['trace']['set_errors']==0 and row['trace']['maximum_error']<1e-5
        summary[arm]=metrics(x[1:])
        print(arm,summary[arm])
    if len(summary)!=6:return
    assert all(all(a['matched_prior_control'])for a in anchors if a['k']==8)
    assert len({x['trace']['residence_sha']for x in allrows+anchors})==1
    by={(v['arm'],v['key']):v for v in allrows}
    changes={}
    for key in ORDER:
        control=by['base',key];repeat=by['repeat',key]
        changes[key]=[name for name in ('seq','pre','logits','routes','scores')if control['trace'][name]!=repeat['trace'][name]]
        if control['answer']!=repeat['answer']:changes[key].append('text')
    contrast={}
    for a,b in [('base','k12'),('base','k12ref'),('base','k16'),('base','k16ref'),('k12','k12ref'),('k16','k16ref')]:
        old={k for k in ORDER if by[a,k]['grade']['exact']};new={k for k in ORDER if by[b,k]['grade']['exact']}
        contrast[a+'_to_'+b]=dict(rescued=sorted(new-old),lost=sorted(old-new),both=len(new&old),neither=len(set(ORDER)-new-old),
           wall_change_pct=round(100*(summary[b]['wall_s']/summary[a]['wall_s']-1),3),
           token_change_pct=round(100*(summary[b]['tokens']/summary[a]['tokens']-1),3))
    eq=dict(exact_root_hashes=len({a['trace']['residence_sha']for a in anchors}),requests=len(allrows),
            control_requests=len(anchors),warmups=6,settings=summary,paired=contrast,repeat_disagreements={k:v for k,v in changes.items()if v},
            row_checks=sum(x['trace']['validated_rows']for x in allrows+anchors),max_error=max(x['trace']['maximum_error']for x in allrows+anchors),
            mode='greedy short cold JSON calls, eight worker threads, 630 fixed expert slots, 40 layers, no MTP. Copy and readback plus vocabulary-logit fingerprinting enabled in all conditions.',
            restored=read(folder/'restoration.json'))
    save(DEST/'results.json',eq);save(DEST/'answers.json',allrows);save(DEST/'anchors.json',anchors)
    with (DEST/'paired.csv').open('w',encoding='utf8',newline='') as out:
        w=csv.writer(out);w.writerow(['case','expected']+ARMS)
        for i in ORDER:w.writerow([i,compact(EXPECTED[i])]+['pass' if by[a,i]['grade']['exact'] else ('form' if by[a,i]['grade']['content'] else 'miss') for a in ARMS])
    print('Results compared:',contrast,'repeat differences:',eq['repeat_disagreements'])
if __name__=='__main__':audit(HOME/'runs'/sys.argv[1])
