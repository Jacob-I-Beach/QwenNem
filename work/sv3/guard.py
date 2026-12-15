"""Isolated post-study patch for an explicit two-limit count contract. No unrestricted prose execution."""
from fresh import *
import gate,checker
def reconcile(source,chosen):
    proof=gate.validate(source,chosen)
    if proof['status']=='supported':return {'state':'certified','text':proof['answer']}
    # Never deliver an unvalidated final candidate for a complete count contract.
    if not source:return {'state':'withhold','text':'I cannot verify a maximum from the available records.'}
    data=checker.parse([source])
    if not data:return {'state':'withhold','text':'I could not verify both limits in a single record.'}
    fixed=data['overhead'];each=data['per'];cap1=data['cap'];cap2=data['other'];want=data['request']
    if fixed>cap1 or (not data['payload_only'] and fixed>cap2):
        return {'state':'withhold','text':'The fixed overhead itself exceeds a total limit. Check the record before proceeding.'}
    # Independent closed form. It must also satisfy substitution and maximality.
    maximum=min((cap1-fixed)//each,(cap2-(0 if data['payload_only'] else fixed))//each)
    proposal=f"Max {maximum} | "+('yes' if want<=maximum else 'no')
    proof=gate.validate(source,proposal)
    if proof['status']!='supported':return {'state':'withhold','text':'The two checks disagree. I cannot verify a maximum.'}
    return {'state':'derived','text':proof['answer'],'audit':proof['proof']}
def guarded_terminal(g,q,dispatch):
    """Intercept only a rejected, final high response after native tool collection in the two experimental policies."""
    wire=dispatch(g,q)
    if g.arm not in ('H','S') or g.flags.get('second',{}).get('status')!='no_valid_candidate' or g.flags.get('guard'):return wire
    source=gate.record(g.case['prompt'],q['messages'])
    replacement=reconcile(source,g.flags.get('later_draft',''))
    g.flags['guard']=replacement
    import native
    return b''.join(native.cassette(replacement['text']))
def audit():
    import itertools
    from judge import head
    trials=0
    for a,b,f,p,net in itertools.product((31,50,78),(28,53,77),(0,11,34),(3,7,16),(0,1)):
        t='unit,per_item,fixed,total_cap,'+('payload_cap' if net else 'second_total_cap')+',requested\n'+f'g,{p},{f},{a},{b},8'
        source=gate.table(t)
        feasible=[n for n in range(100) if n*p+f<=a and n*p+f*(1-net)<=b]
        result=reconcile(source,'Max 500 | yes')
        if feasible:assert result['state']=='derived' and checker.extract(result['text'])==(max(feasible),8 in feasible)
        else:assert result['state']=='withhold'
        trials+=1
    assert reconcile(None,'Max 8 | yes')['state']=='withhold'
    # External checker receives only the observed CSV and prior model proposal.
    original=load(HERE/'receipts/04H.json')
    assert original['flags']['second']['status']=='no_valid_candidate'
    seen=next(e['value']['output'] for e in original['trace'] if e['event']=='tool' and e.get('name')=='read_file')
    repaired=reconcile(gate.table(seen),original['final']);assert head('04',repaired['text'])
    print('Post-hoc checks',trials,repaired['text'])
    return dict(probes=trials,original='04H',result=repaired,source='Only the observed CSV was used for the independent calculation. No primary score was changed.')
def scripted():
    import routes,native,threading
    base=routes.decide
    native.decide=lambda g,q:guarded_terminal(g,q,base)
    def responder(g,q,phase,names):
        if phase=='finish':return native.cassette('Max 29 | yes\nThe second cap counts only items.')
        return routes.demo(g,q,phase,names)
    native.demo=responder
    real_save=native.save
    native.save=lambda p,v:real_save(HERE/'guard-test.json' if p.parent==HERE/'smoke' else p,v)
    with native.nt.QuietServer(('127.0.0.1',0),native.Gateway) as g:
        g.live=False
        thread=threading.Thread(target=g.serve_forever,daemon=True);thread.start()
        try:
            r=native.run_one(g,'04H')
            assert r['completed'] and r['final'].startswith('Max 28 | yes') and r['flags']['guard']['state']=='derived'
            assert not r['errors'] and not r['changed_files']
            return {'native_fixture':'Two invalid scripted candidate answers intercepted in an isolated Desktop session. Observed original CSV, delivered the independently checked maximum, no live model calls.','output':r['final']}
        finally:g.shutdown();thread.join(3)
if __name__=='__main__':
    result=audit()
    result.update(scripted())
    save(OUT/'post-study-guard.json',result)
