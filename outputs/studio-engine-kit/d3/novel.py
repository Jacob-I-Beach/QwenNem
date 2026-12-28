"""Post hoc, no change to any fit or primary answer. Score only the fresh Off prompt boundary."""
import cases,course
def items():
    index={v['id']:v for v in cases.items}
    result=[]
    for i,t in enumerate(cases.schedule()):
        if t['effort']!='none':continue
        req=cases.body(index[t['id']],t['order'],t['effort'])
        item=course.native(dict(id=t['id']+'-'+t['order'],tools=req['tools'],messages=req['messages']))
        assert len(req['messages'])==1
        result.append(dict(item,probe=True))
    assert len(result)==24
    return result
def table(raw,replay,actual):
    table={};expected={c['id']:bool(c['read'])for c in cases.items}
    off=cases.schedule()[44:]
    labels=[expected[t['id']]for t in off]
    ids=[v['id']for v in items()]
    assert [r['id']for r in raw['base']]==ids
    def summary(y):
        counts=dict(correct=sum(a==b for a,b in zip(y,labels,strict=True)),needed=sum(a and b for a,b in zip(y,labels)),extra=sum(a and not b for a,b in zip(y,labels)))
        counts['calls']=[n+45 for n,v in enumerate(y)if v]
        for key in ('0123','2301'):
            counts[key]=sum(a==b for a,b,t in zip(y,labels,off)if t['order']==key)
        left={t['id']:v for v,t in zip(y,off)if t['order']=='0123'}
        right={t['id']:v for v,t in zip(y,off)if t['order']=='2301'}
        counts['flips']=sorted(k for k in left if left[k]!=right[k])
        return counts
    for arm in ('base','single','varied'):
        seq=[r for r in actual if r['arm']==arm and r['effort']=='none']
        assert [r['id']+'-'+r['order']for r in seq]==ids
        table[arm+'-calls']=summary([bool(r['actions'])for r in seq])
    for arm,rows in raw.items():
        assert [r['id'] for r in rows]==ids
        table[arm+'-native']=summary([r['top'][0]==course.TOKEN for r in rows])
    for tag,rows in replay.items():
        assert [r['id']for r in rows]==ids
        table[tag]=summary([r['top']==course.TOKEN for r in rows])
    return table
if __name__=='__main__':
    from local import *
    import native
    plans=items()
    par=read(ROOT/'parity.json')['tests'][44:]
    assert len(plans)==len(par)
    for n,folder in [('base',None),('varied',EXPORTS/'varied'),('back',None)]:
        if folder:require(folder/'side.q8',read(ROOT/'exports.json')['varied']['total']['sha'])
        result=native.submit('parity-'+n,plans[:4]if n=='back'else plans,tap=n=='base',binding=folder)
        assert all(len(r['tokens'])==target['length'] and digest(r['tokens'])==target['digest']for r,target in zip(result,par))
        if n=='back':assert result==rows(RUN/'parity-base/index.jsonl')[:4]
    log('24 exact inputs, both native views, restored')
