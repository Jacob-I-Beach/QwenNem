"""Verify the first consequential computational error and generate a compact teaching contrast."""
from design import *
from itertools import product
def room(session, published, reserve, shared):
    if reserve>session or (shared and reserve>published):return None
    return min(session,published)-reserve if shared else min(session-reserve,published)
def feasible(n,s,m,r,shared):
    return n+r<=s and (n+r<=m if shared else n<=m)
def exercise():
    combos=0;disagreements=0
    for s,m,r in product(range(1,25),range(1,25),range(0,9)):
        for shared in (False,True):
            brute=max((n for n in range(s+1) if feasible(n,s,m,r,shared)),default=None)
            assert room(s,m,r,shared)==brute
            combos+=1
        if room(s,m,r,True)!=room(s,m,r,False):disagreements+=1
    trial=load(HERE/'receipts/s02.json')
    call=next(e for e in trial['trace'] if e.get('name','').endswith('compute_check') and e['event']=='call')
    result=next(e for e in trial['trace'] if e.get('id')==call['id'] and e['event']=='tool')
    assert 'min(o_published, input_ceiling) - input_tokens' in call['args']['code']
    assert 'O fits: True' in result['value']['output']
    samples=[]
    for name,published in [('G',262144),('O',131072)]:
        s,m,r=135168,published,4096
        for shared in [True,False]:
            limit=room(s,m,r,shared)
            samples.append(dict(candidate=name,meaning='total positions' if shared else 'input-only cap (counterfactual)',input=130000,
                 maximum_input=limit,spare=limit-130000,can_fit=feasible(130000,s,m,r,shared),
                 maximality_check=feasible(limit,s,m,r,shared) and not feasible(limit+1,s,m,r,shared)))
    assert [s['maximum_input'] for s in samples]==[131072,131072,126976,131072]
    data=dict(provenance='s02, intermediate code only. Cancelled before a final answer. The missing skill is a separate environment fault. The tool ran arithmetic accurately. Neither the code nor the result establishes hardware memory fit.',
          code_as_written=call['args']['code'],returned=json.loads(result['value']['output'])['stdout'],
          first_observable_issue='The program subtracted the reserve from the profile only. It then compared the available input against an unadjusted total-position limit. A total position limit must also accommodate the reply.',
          invariant='For a proposed input n, check n + reply <= profile AND n + reply <= model. The maximum feasible n passes both, and n+1 fails at least one.',
          cases=samples,enumerated_cases=combos,equations_disagree=disagreements,compared_parameter_triples=combos//2,errors=0,
          limitation='Exhaustive over the small integer grid only. The fraction of different ceilings is not a failure-rate estimate. Input-only labels are counterfactual controls.')
    save(DEST/'limit-check.json',data)
    print(data['enumerated_cases'],data['equations_disagree'],samples)
if __name__=='__main__':exercise()
