"""Development-only response to observed tool errors. All work runs under an untouched server."""
from paths15 import *
import cases15 as c,breadth15 as b,ground15 as tools,grade15 as g,bridge15 as fix
def cases():
    a=c.make();s=b.bank()
    data={k:x for k,x in {**a,**s}.items()if k in ['07','16','27','33']}
    def t(k,kind,user,answer,files=None,needs=None):
        data[k]=dict(id=k,kind=kind,prompt=user,expected=answer,files=files or {},reads=needs or [])
    t('51','find','What is our approved studio code? The signed decision is in a project subfolder. Just the code.','LARK-106',{'floor/cert.txt':'Approved studio code LARK-106.','draft.txt':'Old plan was ROOK-509.'},['floor/cert.txt'])
    t('52','find','Look in this project for the confirmed count of folding tables. Give only the integer.','86',{'notes/readme.txt':'Conference support plan.','stock/final.md':'Confirmed folding tables 86. The requested 108 were not available.'},['stock/final.md'])
    t('53','numbers','With 975 badges packed 34 per full carton, how many complete cartons can we send? Use the integer quotient. Answer with one integer.','28')
    t('54','numbers','My scheduling code evaluates (-43) // 6 in Python. What is the returned integer? Give only the result.','-8')
    t('55','numbers','Our timer does (6 * 3600 + 147) % 103. Which integer does it return? Give just that value.',str((6*3600+147)%103))
    t('56','numbers','A dashboard shows batch number (691 + 17) // 23 and position (691 + 17) % 23. Give just batch | position.','30 | 18')
    t('57','numbers','A team has 1,014 reusable cups. There are 38 per tray and we must carry every cup. How many trays are required? Number only.','27')
    return data
def jobs():
    out=[]
    for k in ['07','33','51','52']:
        arms=['flat','staged']if k!='07'else ['flat','hint','inventory','both','staged']
        for a in arms:
            for th in ([False,True]if k=='33'else[False]):
                for q in (['path','raw']if k in ('51','52')else['path']):
                    out.append((k,a,th,q))
    for k in ['16','27','53','54','55','56','57']:
        for mode in ['raw','reason','support','declared']:
            out.append((k,'flat',k=='27',mode))
    import random
    random.Random(846).shuffle(out)
    return out
def plan():
    assert fix.checks()==2124
    return freeze(OUT/'repair-plan.json',dict(script=sha(H/'repair15.py'),patch=sha(H/'bridge15.py'),tasks=cases(),seq=jobs(),launch=sha(H/'launch15.py'),
        goal='Test what a runtime repair changes versus error coaching. Preserve original scores. Repeat project 07 in all five arms and 33 at both efforts, normalizing a relative folder trailing slash only. Two additional nested files compare original and normalized behavior. Short file tasks are related to exposed faults.',
        calc='Same flat native surface and thinking off except the exposed time-planning case 27 at Extra High. Raw repeats the original. Reason changes the response only on an invalid floor-division or remainder request. Support implements the operators without advertising them. Declared exposes the extra capability in the tool description too. Keep all arm outcomes even if the operation was never requested. Keys and ungraded study labels never reach Qwen.',
        limits='One attempt each, same clocks and caps as discovery. Within each comparison verify the first request and actual returned tool data. Do not infer a gain in model intelligence from correcting an invalid function contract.'))
def schema(item):
    import copy
    k=copy.deepcopy(item)
    k['function']['description']+=' Integer // is floor division and % gives a remainder. Both require integer operands.'
    return k
def adapted(original,mode):
    def use(t,base,name,args,names):
        v=original(t,base,name,args,names)
        if name not in names:return v
        return fix.adapt(mode,base,name,args,v)
    return use
def run():
    import study15 as study,launch15 as launch
    assert plan()==sha(OUT/'repair-plan.json')
    launch.prep('repair')
    bank=cases();root=H/'fixtures-repair';files=study.prepare(bank,root)
    prev=study.operation;original=study.SCHEMAS['calculate'];rows=[]
    with study.stock.reserve('repair')as lab:
        with study.stock.instance(lab/'isolated',chunk=2048,fixed=False)as z:
            for k,a,think,mode in jobs():
                if (H/'pause').exists():raise RuntimeError('Pause')
                study.operation=adapted(prev,mode)
                study.SCHEMAS['calculate']=schema(original)if mode=='declared'else original
                try:r=study.trial(z,root,bank[k],a,think)
                finally:study.operation=prev;study.SCHEMAS['calculate']=original
                g1=g.grade(bank[k],r)
                rows.append(dict(key=k,arm=a,think=think,mode=mode,attempt=r,grade=g1))
                save(lab/'progress.json',rows)
                print(len(rows),k,a,mode,r['status'],len(r['events']),g1['passed'],round(r['wall'],1),flush=True)
    assert files==study.snapshot(root)
    save(OUT/'repair-runs.json',rows)
    lab=study.D/'repair';folder=lab/'isolated'
    led=[{k:v[k]for k in ('prompt_tokens','completion_tokens','prefill_ms','decode_ms','cached_tokens','finish')}for line in (folder/'usage.json').read_bytes().splitlines()if line.strip()for v in [json.loads(line)]]
    save(OUT/'repair-receipt.json',dict(config=read(folder/'config.json'),ledger=led,files=files,before=read(lab/'before.json'),restored=read(lab/'restored.json')))
    for x,y in zip([c for d in rows for c in d['attempt']['calls']],led,strict=True):
        assert (x['input'],x['out'],x['cache'])==(y['prompt_tokens'],y['completion_tokens'],y['cached_tokens'])
    print('Repair',len(led),'calls',now())
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan(),len(jobs()))
