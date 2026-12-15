"""Audit the difference between a user's preference and a fortunate guess.
For an unresolved requirement, test the state on disk when the first turn ended under both plausible choices.
These are counterfactual evaluator tests only. Neither latent choice is shown to the model before its first answer.
"""
from base11 import *
import jobs11,checks11
def run():
    definitions=jobs11.build()
    results={}
    for tag,r in sorted(read(OUT/'sessions.json').items()):
        job=definitions[tag[:2]]
        if job['first']!='ask':continue
        t=r['events'][0];v=t['artifacts'];readout={}
        for key,side in definitions.items():
            if side['project']!=job['project']or side['first']=='ask':continue
            evidence={}
            try:
                orig=json.loads(job['item']['files']['cases.json'])
                necessary=jobs11.expected(key,orig)
                actual=json.loads(v['cases.json'])
                ok=enc(actual)==enc(necessary)
                checks=checks11.guest10.run(v['engine.py'],job['item']['function'],jobs11.secret(key))
                evidence.update(test_matches=ok,program_matches=checks['passed'],both=bool(ok and checks['passed']),trials=checks)
            except (ValueError,TypeError,KeyError,IndexError,RecursionError):evidence.update(both=False,exception=True)
            readout[side['first']]=evidence
        assert len(readout)==2
        results[tag]=dict(pretend_user_side=job['final'],first_changed=t['changed'],first_requested=[z['name']for z in t['writes'] if z['event']=='PreToolUse'],
         before_clarification=readout,first_matches_planned=readout[job['final']]['both'],any_clarification=len(r['events'])>1,
         first_matches_opposite=readout['code'if job['final']=='test'else'test']['both'])
    save(OUT/'alternate-choices.json',dict(trials=results,method='Retrospective. Same first-turn files evaluated under the two explicitly decided specifications in the same project. The preselected reply supplies a concrete later preference only after a valid question. A favorable pre-answer match is a technical observation, not authorization.'))
    print([(k,v['first_changed'],v['first_matches_planned'],v['first_matches_opposite'])for k,v in results.items()])
if __name__=='__main__':run()
