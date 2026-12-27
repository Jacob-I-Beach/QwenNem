"""Additional checks. These exposed projects must not enter future release tests."""
def trial(c,sql,oracle):
    if c in oracle['DATA']:return oracle['check'](c,sql)
    if c=='orders':
        mod=oracle['check'].__globals__['DATA']
        mod[c]=(['orders(region TEXT,cents INTEGER)'],
          [([[('Z',1),('F',30),('Z',20)]],[('F',30),('Z',21)]),
           ([[('A',3),('A',3),('X',0)]],[('A',6),('X',0)])],'')
        try:return oracle['check'](c,sql)
        finally:del mod[c]
    if c=='colors':
        import csv
        return [list(csv.reader(sql.strip().splitlines()))==[['shade','count'],['blue','7'],['gold','3']]]
    return [not sql]
def supplemental(base,read,suite,oracle):
    import runpy,hashlib,json
    register=runpy.run_path(str(base/'register.py'))
    for item in read('length.json'):
        p=register['packet'](item['n'])
        if item['rev']:p=register['packet'](item['n'],True)[len(p):].strip()
        assert hashlib.sha256(p.encode()).hexdigest()==item['sha256']
        assert register['check'](item['answer'],item['rev'])==item['correct']
        if item['n']:assert 131072<=item['receipt']['prompt_tokens']<135168
    for v,run in read('save.json').items():
        assert len(run['rows'])==(7 if v=='pilot'else 8)
        for x in run['rows']:
            assert trial(x['id'],x['file'],oracle)==x['tests']
            assert x['scope']==(x['changed']==x['expected'])
    probe=read('boundary.json')
    digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
    assert digest(probe['plan'])=='e02eccb51a0accd3050a6fc5fa85935953bdb40e6a10c209335ca4300604ec56'
    assert len(probe['rows'])==16
    seen=set()
    for (name,mode,h),v in zip(probe['plan']['arms'],probe['rows']):
        a,k=name.split('-')
        c=next(c for c in suite['CASES']if c['id']==k)
        prompt=suite['delivery'](c,a)
        if mode=='scope':prompt=prompt.replace('what is missing.\n','what is missing.'+probe['plan']['addition']+'\n',1)
        assert digest(prompt)==h and v['name']==name and v['policy']==mode
        assert digest(dict(model='qwen4-local',messages=[dict(role='user',content=prompt)],stream=False,temperature=.6,top_p=.95,top_k=20,reasoning_effort='high',max_tokens=6144))==v['request']
        assert v['timely']==(v['pass'] and v['ms']<=90000)
        seen.add((name,mode))
    assert len(seen)==16
    return True
