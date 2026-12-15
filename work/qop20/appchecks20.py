"""Consistency checks, paired regression sentinels and Version 1 coverage."""
from paths20 import *
import capscore20,cap20,score20,verify20,feedback20,validate20,link20,candidate20,ledger20,copy,math
def run():
    machine=read(RESULTS/'machine.json')
    assert machine['cases']==score20.project(RESULTS,RESULTS,False)
    assert machine['summary']==score20.summarize(machine['cases'])
    cap=read(RESULTS/'capability-grades.json')
    assert capscore20.score(read(RESULTS/'capability.json'),read(RESULTS/'capability-review.json'))==cap['cases']
    j=candidate20.pair_tables(RESULTS,RESULTS)
    assert all(not j[t]['net']and not j[t]['regressions']and j[t]['seconds'][0]==j[t]['seconds'][1]for t in ('direct','high','projects'))
    assert not j['screen']['any_improvement']and not j['screen']['can_promote']
    def substitute(rows):
        other=copy.deepcopy(rows)
        win=next(k for k,v in rows.items()if not v['machine_pass']);loss=next(k for k,v in rows.items()if v['machine_pass'])
        other[win]['machine_pass']=True;other[loss]['machine_pass']=False
        other[loss]['scope']=False;other[loss]['wall']+=7
        d=score20.compare(rows,other,'machine_pass',True)
        assert d['net']==0 and d['regressions']==[loss]and d['wins']==[win] and d['change_pct']>0
        assert d['new_scope_errors']==[loss]
        return True
    assert substitute(machine['cases'])
    answer=link20.readrows(TEACH/'decisions.jsonl');catalog=link20.readrows(TEACH/'catalog.jsonl')
    assert link20.connect(catalog,answer)==read(TEACH/'families.json')
    assert validate20.test(answer)==read(TEACH/'validation.json')
    mapping=read(OUT/'feedback-v1/mapping.json')
    for key,attr in mapping['sources'].items():assert sha(O/attr['path'])==attr['sha']
    assert len(mapping['links'])==35
    first=[k for k,v in mapping['links'].items()if not v['repeat']]
    assert len(first)==32
    for q in [z for z in mapping['links'].values()if z['repeat']]:
        old=next(mapping['links'][k]for k in first if mapping['links'][k]['parent']==q['parent'])
        assert old['hashes']==q['hashes'][::-1]
    ctrl=dict(packet=mapping['packet'],scope='calibration',ratings=[dict(id=k,before='B'if v['reversed']else'A',after='',reason='test',exposure='uncertain',revealed=False)for k,v in mapping['links'].items()])
    demo=feedback20.decode(ctrl,mapping);assert demo['consistent']==demo['repeat_pairs']==3 and demo['training_votes']==0
    for field,value in [('scope','training'),('packet','different'),('ratings',ctrl['ratings']*2)]:
        test=dict(ctrl);test[field]=value
        try:feedback20.decode(test,mapping)
        except ValueError:pass
        else:raise ValueError('invalid feedback was accepted')
    qs=read(SUITE/'protocol.json')
    assert all(sha(H/k)==v for k,v in qs['source'].items())
    layers=read(RESULTS/'reviewed.json');summary=layers['summary'];r=layers['cases']
    metrics={k:dict(accept=v['accepted'],reason=v['note'],claim_issue=v['reason']=='extra_claim')for k,v in r.items()}
    extras=[i for i,v in metrics.items()if v['claim_issue']]
    approval=dict(version=qs['version'],created=now(),suite_sha=sha(SUITE/'protocol.json'),
        baseline=dict(path='baseline',daily_model=read(RESULTS/'integrity.json')['configuration']['active'],tier1={k:dict(primary=v['delivery'],conclusion=v['content'])for k,v in cap['summary'].items()},
          tier2=dict(machine=machine['summary']['success'],review=summary['success'],paired=summary['both'],extra_claims=extras,including_claims=sum(v['accept']and not v['claim_issue']for v in metrics.values())),
          long=read(RESULTS/'archive-grades.json')['delivery']),
        promotion=False,closed_reserve=True,human_ratings=0,candidates=[])
    save(OUT/'versions.json',approval)
    desc=dict(comparison_identity=True,same_total_with_swapped_success_and_scope_failure_detected=True,
       applied_overlay=False,registered_candidates=0,integrity=True,teacher_rules=True,feedback_reverse_verified=3,
       invalid_packet_rejections=3,synthetic_ballot_checks_only=True,baseline_runs=1)
    save(RESULTS/'program-checks.json',desc)
    print(approval)
if __name__=='__main__':run()
