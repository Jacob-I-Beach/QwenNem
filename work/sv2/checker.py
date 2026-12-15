"""Check only a publicly visible capacity ticket and a proposed decision. No task or grade identifiers."""
import re,json
def strings(x):
    if isinstance(x,str):
        if x.strip().startswith(('{','[')):
            try:yield from strings(json.loads(x));return
            except ValueError:pass
        yield x
    elif isinstance(x,list):
        for v in x:yield from strings(v)
    elif isinstance(x,dict):
        if 'text' in x:yield from strings(x['text'])
        elif 'lines' in x:yield from strings(x['lines'])
        elif 'passages' in x:yield from strings(x['passages'])
        elif 'matches' in x:
            for val in x['matches']:yield val.get('excerpt','')
        elif 'output' in x:yield from strings(x['output'])
def parse(texts):
    result={}
    fields={'whole':r'Combined limit (\d+) (\w+)','second':r'(Payload-only|Second combined) limit (\d+) (\w+)',
       'overhead':r'Fixed overhead (\d+) (\w+)','each':r'Each \w+ uses (\d+) (\w+)','request':r'Proposed count (\d+)'}
    s='\n'.join(texts)
    for k,p in fields.items():
        values={m.groups() for m in re.finditer('^'+p+r'\s*$',s,re.M)}
        if len(values)!=1:return None
        result[k]=values.pop()
    if len({result[k][-1] for k in ('whole','second','overhead','each')})!=1:return None
    if int(result['each'][0])<1:return None
    return dict(cap=int(result['whole'][0]),other=int(result['second'][1]),unit=result['whole'][1],
        payload_only=result['second'][0]=='Payload-only',overhead=int(result['overhead'][0]),per=int(result['each'][0]),request=int(result['request'][0]))
def extract(draft):
    text=re.sub(r'[*_#~\x60]','',draft)
    m=re.match(r'^\s*max(?:imum)?\s*[:=]?\s*(\d{1,8})\b[^|\n]{0,26}\|\s*(yes|no)\b',text,re.I)
    if m:return int(m[1]),m[2].lower()=='yes'
def check(texts,answer):
    data=parse(texts)
    if not data:return {'status':'no_complete_ticket'}
    pair=extract(answer)
    if not pair:return {'status':'unparsed_proposal'}
    def test(n):
        payload=data['per']*n
        combined=payload+data['overhead']
        loads=[combined, payload if data['payload_only'] else combined]
        limits=[data['cap'],data['other']]
        return {'count':n,'loads':loads,'limits':limits,'fits':all(x<=y for x,y in zip(loads,limits))}
    n,prediction=pair
    a,b,c=test(n),test(n+1),test(data['request'])
    fails=[]
    if not a['fits']:fails.append('The proposed maximum itself breaks a limit.')
    if b['fits']:fails.append('One more than the proposed maximum also fits.')
    if c['fits']!=prediction:fails.append('The proposed order verdict disagrees with substitution.')
    return {'status':'violation' if fails else 'consistent','violations':fails,'tests':[a,b,c],
        'second_includes_overhead':not data['payload_only'],'unit':data['unit']}
