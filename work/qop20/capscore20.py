from paths20 import *
import cap20,length20,format20,collections
def score(d,review=None):
    inp=read(SUITE/'inputs.json')['capability'];refs=read(SUITE/'keys.json')['capability']
    plan=read(SUITE/'protocol.json')
    assert len(d['usage'])==len(d['replies'])==65
    out={}
    for s,q,i,e in zip(plan['series'],d['replies'][1:],d['usage'][1:],d['records'][1:],strict=True):
        k=q['id'];m=q['mode'];ident=k+'-'+m
        assert k==s['id']and m==s['mode']and q['input_hash']==digest(enc(inp[k]))
        assert (i['prompt_tokens'],i['completion_tokens'],i['cached_tokens'])==(q['input'],q['output'],q['cached'])
        assert i['finish']==q['stop']
        ref=refs[k];reply=q['text'];first=cap20.direct_grade(ref,reply)
        rendered,rule=format20.unwrap(inp[k][0]['content'],reply,q['stop'])
        raw=first['machine']and q['stop']=='stop'
        repaired=cap20.direct_grade(ref,rendered)['machine']and q['stop']=='stop'
        extra={}if review is None else review[ident]
        if review is not None:assert extra['reply_hash']==digest(reply.encode())
        out[ident]=dict(q,area=ref['area'],family=ref['family'],form=ref['form'],placement=e['before']['hash'],score_fingerprint=e['logits']['digest'],
            indicator=first['signal'],contract=first['contract'],delivery=raw,normalized=rendered,rule=rule,replay=repaired,**extra)
    return out
def baseline_review():
    d=read(RESULTS/'capability.json');rows=score(d)
    # Human-readable output manually inspected. Corrected contradictions remain visible.
    labels={}
    for k,v in rows.items():
        repaired=k in ('G06-direct','G07-direct','G14-direct')
        flag=k=='G02-direct'
        msg=('Wrong reduced fraction. The two likelihoods give 8/23.'if flag else
             'The reply initially supplied a different value and corrected it before finishing.'if repaired else
             'The final meaning is correct. The response violates the literal delivery rule.'if not v['delivery']else'Correct final result in the requested form.')
        labels[k]=dict(reply_hash=digest(v['text'].encode()),content=not flag,reliable=not flag and not repaired,
                       conflict=repaired,review=msg)
    return labels
def summary(rows):
    out={}
    for mode in ('direct','high'):
        v=[x for x in rows.values()if x['mode']==mode]
        data={k:sum(x[k]for x in v)for k in ('wall','input','cached','output','delivery','replay','read','decode')}
        if all('content'in x for x in v):data.update({k:sum(x[k]for x in v)for k in ['content','reliable','conflict']})
        data.update(n=len(v),natural=sum(x['stop']=='stop'for x in v),rate=60*data['delivery']/data['wall'],repaired=[x['id']for x in v if x['replay']and not x['delivery']],lost=[x['id']for x in v if not x['replay']and x['delivery']])
        out[mode]=data
    return out
def archive(d):
    layout=read(SUITE/'archive-layout.json')
    assert len(d['usage'])==3 and len(d['replies'])==3
    text=length20.render(layout['records'],layout['pad'],length20.materials())
    assert digest(text.encode())==layout['first_hash']
    rows=[];msgs=[dict(role='system',content=length20.SYSTEM)]
    for i,(request,r,l) in enumerate(zip(length20.TASKS,d['replies'],d['usage'],strict=True)):
        msgs.append(dict(role='user',content=text if not i else request[1]))
        assert r['id']==request[0]and r['input_hash']==digest(enc(msgs))
        assert (r['input'],r['output'],r['cached'])==(l['prompt_tokens'],l['completion_tokens'],l['cached_tokens'])
        msgs.append(dict(role='assistant',content=r['text']))
        rows.append(dict(r,passed=length20.grade(i,r['text'])['machine']and r['stop']=='stop'))
    return dict(rows=rows,delivery=all(x['passed']for x in rows),actual=rows[0]['input'],cold=rows[0]['wall'],warm=[x['wall']for x in rows[1:]],prefixes=[x['cached']for x in rows],depths=layout['offsets_in_body'])
def main():
    labels=baseline_review()
    save(RESULTS/'capability-review.json',labels)
    v=score(read(RESULTS/'capability.json'),labels)
    d=dict(cases=v,summary=summary(v),format_controls=format20.selfcheck(),notice='The anchored delivery rule is unchanged. Content and contradicted openings were inspected by Codex after the run. The normalization replay was designed on these outputs. It needs a prospective test and does not change baseline results.')
    save(RESULTS/'capability-grades.json',d)
    print(d['summary'])
    ll=archive(read(RESULTS/'archive.json'));save(RESULTS/'archive-grades.json',ll);print('long',ll['delivery'])
if __name__=='__main__':main()
