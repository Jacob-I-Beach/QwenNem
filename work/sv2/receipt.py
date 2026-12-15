"""Offline candidate for explicit typed maximum-count contracts. Leave unrelated requests alone.
It checks a model-proposed number. It never searches for an answer or sees an evaluation key."""
import re,json
from checker import check,parse,strings
def ticket_texts(prompt,events):
    # Never ground a ticket in the model's own computation, user-facing prose, or search query.
    full=[prompt]
    for ev in events:
        if ev.get('event')!='tool' or ev.get('name','').split('__')[-1] not in ('read_note','read_file','tool_call'):continue
        val=ev.get('value',{}).get('output','')
        try:src=json.loads(val)
        except (ValueError,TypeError):continue
        if isinstance(src,dict) and isinstance(src.get('lines'),list) and src.get('more') is False and src.get('start_line')==1:
            full.append('\n'.join(src['lines']))
    return full
def recognized(lines):
    # Full and unambiguous in one record. Never combine partial records.
    all_fields=parse(lines)
    valid=[s for s in lines if parse([s])]
    if not all_fields or len(set(valid))!=1:return None
    if any(not (0<=v<=10**8) for v in all_fields.values() if isinstance(v,int)):return None
    return all_fields
def assess(prompt,events,answer):
    lines=ticket_texts(prompt,events)
    if 'Max N | yes' not in prompt or 'Max N | no' not in prompt:return {'status':'out_of_contract'}
    data=recognized(lines)
    if not data:return {'status':'no_unambiguous_record'}
    plain=re.sub(r'[*#~_\x60]','',answer)
    heads=list(re.finditer(r'\bmax(?:imum)?\s*[:=]?\s*(\d{1,8})\b[^|\n]{0,26}\|\s*(yes|no)\b',plain,re.I))
    candidates=[(int(m[1]),m[2].lower()) for m in heads]
    proofs={}
    for n,v in candidates:
        h=f'Max {n} | {v}'
        trial=check(lines,h)
        if trial['status']=='consistent':proofs[h]=trial
    out={'headers':len(heads),'conflicting':len(set(candidates))>1,'valid_candidates':len(proofs)}
    if len(proofs)!=1:return dict(out,status='no_valid_candidate')
    header,p=next(iter(proofs.items()))
    a,b,c=p['tests'];unit=data['unit'];v=['combined','combined' if p['second_includes_overhead'] else 'payload-only']
    j=next(i for i in range(2) if b['loads'][i]>b['limits'][i])
    label=('first' if j==0 else 'second')+' '+v[j]+' limit'
    verdict='fits both limits' if c['fits'] else 'exceeds the '+label
    # If the order fails the other limit first as well, the one singled out still fails.
    assert a['fits'] and not b['fits'] and (c['fits'] or c['loads'][j]>c['limits'][j])
    line=(f"The {label} is {a['limits'][j]:,} {unit}. At {a['count']}, it counts {a['loads'][j]:,} {unit} and both limits hold. "
       f"One more would need {b['loads'][j]:,} {unit}. The proposed count of {c['count']} {verdict}.")
    return dict(out,status='supported',proof=p,answer=header+'\n'+line)
def selftest():
    from itertools import product
    trials=0
    for a,b,f,u,j in product([60,91],[56,80],[9,23],[4,9],[False,True]):
        valid=[n for n in range(100) if f+n*u<=a and (0 if j else f)+n*u<=b]
        n=max(valid)
        for want in (n-1,n,n+1):
            body=f"Combined limit {a} m\n"+('Payload-only' if j else 'Second combined')+f" limit {b} m\nFixed overhead {f} m\nEach panel uses {u} m\nProposed count {want}"
            s=body+'\nMax N | yes or Max N | no'
            yes='yes' if want in valid else 'no'
            correct=f'Max {n} | {yes}'
            wrong=f'Max {n+1} | {yes}'
            assert assess(s,[],wrong)['status']=='no_valid_candidate'
            for answer in (correct,correct+'\n'+wrong,wrong+'\n'+correct):
                result=assess(s,[],answer);assert result['answer'].startswith(correct)
                assert result['conflicting']==(wrong in answer)
                trials+=1
            assert assess(s+'\nProposed count 431',[],correct)['status']=='no_unambiguous_record'
            assert assess(s.replace('overhead','unavailable'),[],correct)['status']=='no_unambiguous_record'
            assert assess(body,[],correct)['status']=='out_of_contract'
            assert assess('Max N | yes or Max N | no',[dict(event='tool',name='compute_check',value={'output':json.dumps(dict(start_line=1,lines=body.splitlines(),more=False))})],correct)['status']=='no_unambiguous_record'
    print('Positive and mixed drafts tested',trials,'plus 480 rejection checks')
if __name__=='__main__':selftest()
