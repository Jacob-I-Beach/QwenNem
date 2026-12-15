"""Matched scoring of placement, activation of drafting, and history on identical prompt bytes."""
from paths17 import *
import itertools
def normalize(s):return s.strip().strip('*. _\n"'+chr(96)+"'").strip().casefold()
def bits(point):return int(point['mask'],16)
def dist(p,q):
    assert p['n']==q['n']
    v=(bits(p)^bits(q)).bit_count()
    assert v%2==0
    return v//2
def grade(y,t):
    return bool(y['stop']=='stop' and normalize(y['text'])==normalize(t['target']))
def receipt(q,pack):
    rows=q['rows'];cfg=q['config']
    # A loaded profile with swaps explicitly disabled uses the native adaptive launch
    # flag (fixed mode ignores profiles). Verify its actual constancy on all three readings.
    warm=bool(q.get('resident_fixed',False))
    assert cfg['fixed']==(pack[0]=='F'and not warm) and cfg['draft_active']==bool(int(pack[1]))and cfg['mtp']==1
    if warm:assert pack[0]=='F'and len(q['loaded_profile'])==64
    assert len(rows)==27
    for j,(r,l)in enumerate(zip(rows,q['ledger'],strict=True)):
        assert r['out']==l['completion_tokens'] and r['n']==l['prompt_tokens'] and l['cached_tokens']==0
        assert digest(r['text'].encode())==r['reply'] and abs(l['prefill_ms']/1000-r['read'])<.00001 and abs(l['decode_ms']/1000-r['write'])<.00001
        assert 0<=r['drafts'][1]<=r['drafts'][0]
        if j:assert rows[j-1]['end']['mask']==r['before']['mask']and rows[j-1]['end']['slot_hash']==r['before']['slot_hash']
        for stage in ('before','ready','end'):
            assert r[stage]['n']==cfg['slots']==bits(r[stage]).bit_count()
            if cfg['fixed']or warm:assert r[stage]['slot_hash']==rows[0]['before']['slot_hash']
    assert bool(sum(r['drafts'][0]for r in rows))==cfg['draft_active']
def outcomes(data=None):
    plan=read(OUT/'stability-plan.json')
    if data is None:data={t:read(OUT/(t+'.json'))for t in plan['order']}
    questions=plan['cases']
    states={};targets={}
    for arm,v in data.items():
        receipt(v,arm)
        all_rows=v['rows'];targets[arm]=rr=v['rows'][3:]
        expected=plan['primers'][arm[-1]]+questions
        for r,item in zip(all_rows,expected,strict=True):
            q=dict(model='qwen4-local',temperature=0,seed=84751,max_tokens=item.get('limit',64),messages=item['messages'],stream=False,reasoning_effort='none',chat_template_kwargs={'enable_thinking':False})
            assert digest(enc(q))==r['request']and item['id']==r['id']
        score=[grade(r,t)for r,t in zip(rr,questions)]
        drafts=sum(r['drafts'][0]for r in rr);accepted=sum(r['drafts'][1]for r in rr)
        total=sum(r['wall']for r in rr);decode=sum(r['write']for r in rr);out=sum(r['out']for r in rr)
        states[arm]=dict(passed=sum(score),time=total,generated=out,throughput=60*sum(score)/total,rate=out/decode,
           accepted=accepted,proposed=drafts,limits=sum(r['stop']=='length'for r in rr),
           initial=all_rows[0]['before']['slot_hash'],boot=v['config']['slots'],
           priming=[r['out']for r in all_rows[:3]],carry=dist(all_rows[0]['before'],rr[0]['before']),
           masks=len({r['end']['slot_hash']for r in rr}),scores=score,read_seconds=sum(x['read']for x in rr),decode_seconds=decode)
    assert len(set(x['initial']for x in states.values()))==1
    def compare(a,b):
        s=states[a]['scores'];t=states[b]['scores'];x,y=targets[a],targets[b]
        assert all(z['request']==k['request']for z,k in zip(x,y))
        before=[dist(z['before'],k['before'])for z,k in zip(x,y)]
        ready=[dist(z['ready'],k['ready'])for z,k in zip(x,y)]
        text=[item['id']for z,k,item in zip(x,y,questions)if z['reply']!=k['reply']]
        return dict(src=a,dst=b,n=len(s),reply_different=len(text),different=text,
             changed=sum(v!=w for v,w in zip(s,t)),first_gap=before[0],median_gap=statistics.median(before),
             ready_gap=statistics.median(ready),last_gap=before[-1],mean_gap=statistics.mean(before),slot_differences=before,
             gain=[item['id']for item,v,w in zip(questions,s,t)if w and not v],loss=[item['id']for item,v,w in zip(questions,s,t)if v and not w])
    tests={}
    for f in 'FA':
        for k in '01':
            stem=f+k
            tests[stem+'-history']=compare(stem+'N',stem+'T')
            tests[stem+'-repeat']=compare(stem+'N',stem+'R')
        for h in 'NTR':tests[f+h+'-draft']=compare(f+'0'+h,f+'1'+h)
    for k in '01':
        for h in 'NTR':tests[k+h+'-placement']=compare('F'+k+h,'A'+k+h)
    summary={}
    for base in ['F0','F1','A0','A1']:
        a=[states[base+s]for s in 'NTR']
        duration=sum(z['time'] for z in a)
        correct=sum(z['passed']for z in a)
        summary[base]=dict(total_s=duration,mean_s=duration/3,correct=correct,rate=sum(z['generated']for z in a)/sum(z['decode_seconds']for z in a),
          per_min=correct*60/duration,limits=sum(z['limits']for z in a),drafts=sum(z['proposed']for z in a),accepted=sum(z['accepted']for z in a))
    return dict(boots=states,contrasts=tests,totals=summary)
if __name__=='__main__':
    out=outcomes();save(OUT/'stability-results.json',out)
    for k,v in out['contrasts'].items():print(k,v['reply_different'],v['changed'],v['first_gap'],v['median_gap'],v['last_gap'])
    print(out['totals'])
