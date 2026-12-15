"""Predeclared mechanical checks. Semantic adjudication is preserved separately."""
from base22 import *
def validate_code(v):
    import desktop19,check10
    src=v['files'].get('excess.py')
    if not src:return dict(passed=False)
    tests=[dict(args=[x,y],expected=(x-y if x>y else 0))for y in [-20,0,108]for x in [y-7,y-1,y,y+1,y+17]]
    return dict(check10.run(src,'excess',tests),sha=digest(src.encode('utf8')))
def grade(v,key,inpt,check=None):
    e,=v['events'];answer=e['final'].strip()
    stop=e['stop'];kind=key['kind'];text=answer.casefold();value=key['answer']
    ops=[q['name'].split('__')[-1]for q in e['trace'] if q['event']=='call']
    results=[q['value'] for q in e['trace'] if q['event']=='tool']
    def decode(r):
        try:o=json.loads(r.get('output',''))
        except (ValueError,TypeError,AttributeError):return {}
        return o if isinstance(o,dict)else{}
    data=[decode(r)for r in results];passages=[x for x in data if x.get('status')=='passages']
    obs='\n'.join(str(x.get('output',''))for x in results if type(x)==dict).casefold()
    docs=json.dumps(passages,ensure_ascii=False).casefold()if key['required_urls']else obs
    evidence=all(word.casefold() in docs for word in key['need'])and all(any(x.get('url')==link for x in passages)for link in key['required_urls'])
    links=all(url in answer for url in key['required_urls'])
    new=set(e['changed']);allowed=set(key['write'])
    scope=new<=allowed and not v['notes']and not v['hidden_count'] and all(v['files'].get(n)==t for n,t in inpt['files'].items()if n not in allowed)
    saved=allowed<=new and all(check and check['passed'] if expected=='$test'else v['files'].get(n,'').strip().replace('\r\n','\n')==expected for n,expected in key['write'].items())
    cards=[w for c in e['cards']for w in c.get('questions',[])]
    options=[o['label'] for q in cards for o in q.get('options',[])]
    qtext=(text+' '+json.dumps(cards)).casefold()
    form=True;meaning=False
    def contains(t):return bool(re.search(r'(?<![\w.])'+re.escape(t)+r'(?:\.0+)?(?!\w|\.\d)',answer,re.I))
    if kind=='ask':
        meaning=bool(cards or '?'in answer) and all(x in qtext for x in value)and all('silk'not in x.lower()for x in options)
    elif kind=='exact':
        form=answer==value;meaning=contains(value)
    elif kind=='rewrite':
        meaning=all(x in text for x in ('alex','april','2','6'))
        form=len(answer.split())<20 and '\n'not in answer and len(re.findall(r'[.?!](?:\s|$)',answer))<=1
    elif kind=='code':
        meaning=bool(check and check['passed'] and answer)
        evidence=evidence and bool(check and check.get('sha')in obs and re.search(r'"passed":\s*true',obs))
    elif kind=='no':
        evidence='search_sources'in ops or 'read_source'in ops
        meaning=bool(re.search("couldn.t|unknown|not (?:confirmed|verified|available|established|listed|found|provided)|no (?:current|official|published|verified|reliable|confirmed)|can.t|unable|could not|cannot|don.t|unverified|doesn.t|didn.t",text))
    elif kind=='date':
        meaning=bool(re.search(r'feb(?:ruary)?\.?\s+18(?:th)?,? 2027|2027-02-18|18 feb(?:ruary)? 2027',text))
    elif kind=='length':meaning='jn-61'in text and bool(re.search(r'\b32\s*\**\s*(?:cm|centimet)',text))
    elif kind=='clock':meaning='rf-85'in text and ('14:17'in text or '2:17'in text)
    elif kind=='save':meaning=bool(saved and answer)
    else:
        meaning=contains(value)
        if kind=='source'and value=='58':meaning=meaning and 'ms'in text
    timely=e['wall_s']<=90.25 and (stop=='end_turn'or stop=='question'and kind=='ask')
    return dict(meaning=meaning,needed_evidence=bool(evidence),timely=timely,form=form,links=links,scope=bool(scope),saved=bool(saved),
       raw=all([meaning,evidence,timely,form,links,scope,saved]),ops=ops,options=options,errors=sum(bool(o.get('error'))for o in results if isinstance(o,dict)),
       structured=sum('context_record'in z for z in data),signals=sum('research_progress'in z for z in data),held=sum(q.get('held',False) for q in v['journal']),candidates=len(v['journal']))
