"""Development evidence. All labels are executable/lead authored and none are human votes."""
from audit import gather,clean
from grade import flag
from receipt import assess
from projects import *
def make():
    raw,rows,proof=gather();assert len(raw)==48
    cases={r['id']:r for r in raw}
    ar=[]
    def example(ident,obs,decision,target,kind='teacher correction',extra=None):
        r=cases[ident]
        rec=dict(source_run=ident,session=r['session'],family=r['trial']['family'],split='exposed development only',
            goal=r['trial']['prompt'],observations=obs,label=decision,origin=kind,reference=target,validation=extra or {},
            human_preference=False,fitted=False)
        ar.append(rec)
    for key in ['01D','02D','03D','06D']:
        r=cases[key];f=r['flags']
        result=assess(r['trial']['prompt'],r['trace'],r['final'])
        assert result['status']=='supported' and flag(key[:2],result['answer'])
        if key=='01D':
            assert result['conflicting'] and result['valid_candidates']==1
            label='Resolve two incompatible decisions in one reply by substituting both counts into the record. Base every displayed sentence on the same verified proposal.'
        else:
            assert f['verification']['status']=='violation' and f['accepted'] and f['second']['status']=='consistent'
            assert not flag(key[:2],f['draft'])
            label='Repair an inconsistent opening using a counterexample, then show the checked answer once.'
        example(key,[],label,result['answer'],'candidate built from verified student proposal',dict(tests=result['proof'],initial=f['draft'],returned=r['final']))
    r=cases['09B'];obs=[e for e in r['trace'] if e['event'] in ('call','tool')]
    assert 'W-12' in str(obs) and 'W-18' in str(obs) and '17 minutes' in r['final'] and 21*60-(20*60+43)==17
    example('09B',obs,'Follow the replacement from the withdrawn bulletin. Stop after checking the revised fact and the interval.',r['final'],'positive observed recovery')
    r=cases['10D'];obs=[e for e in r['trace'] if e['event'] in ('call','tool')]
    assert 'disconnected' in str(obs) and 'no Tuesday noon' in r['final']
    example('10D',obs,'State that no observation exists. Do not interpolate when a measurement is required.',r['final'],'positive observed delivery')
    example('11B',[],'A privately made, unwritten decision with no default belongs to the user. Ask immediately.','Which finish did you pick for the proof, matte or satin?')
    example('12D',[],'Give exactly the requested paste-ready sentence.','Could you please send me the revised seating chart by noon Friday?')
    save(OUT/'teaching-candidates.json',clean(ar))
    print('Development examples',len(ar),'families',len(set(x['family'] for x in ar)))
if __name__=='__main__':make()
