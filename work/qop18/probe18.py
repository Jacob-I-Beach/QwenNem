"""On real weights, change the execution path of one expert while keeping the selected IDs at that layer."""
from paths18 import *
import lab18 as lab
def sets():
    learn=[x for x in read(PRIOR/'label-data.json')['items']if x['fmt']=='letters']
    replicate=[x for i,x in enumerate(read(PRIOR/'new-activation.json')['items']) if i%4<2]
    assert len(learn)==len(replicate)==24
    return dict(cal=('numerical',learn),rep=('narrative',replicate))
def plan():
    return freeze(OUT/'probe-plan.json',dict(engine=sha(lab.BIN),script=sha(H/'probe18.py'),lab=sha(H/'lab18.py'),jobs=sets(),
     origin={k:sha(PRIOR/(k+'-set.f32'))for k in ('numerical','narrative')},
     design='Prior exposed paired prompts only. One last-position forward after the same prefix on the same fixed set. At each layer separately switch the heaviest selected expert between CPU and GPU by exchanging its residency with an inactive one in the same layer. Compare the eighth selected weight and two inactive identities. Confirm identical IDs and coefficients at that layer and all preceding routes. Require exact output and routes for inactive swaps and final restoration. Direct greedy one-position scoring. No training.',
     predictions='Mean absolute change in correct-vs-other margin will be higher at ranks 1 than 8, and at blocks 0-9 than 30-39 at rank 1 because earlier changes have more room to propagate. Report centered logit RMS, first token and forced pair flips, downstream selection changes, block 24 vs neighbors, 35 and 38. Explore deviations. Distinguish path sensitivity from quality. The masked choice is not a deployable answer.',
     transfer='Freeze two most sensitive blocks in each four-block pool by absolute rank-1 margin movement on cal, ties by lower index. Test whether those twenty average higher movement on rep. Rep changes prior preload, examples and format together. Split by whole topic. No individual-expert claim. Test both layer masks as cache policies. A stronger rank need not improve answers. Synthetic history only, $0.'))
def run():
    lab.check()
    print('Plan',plan(),flush=True)
    with lab.st.reserve('device')as root:
        for k,(name,items)in sets().items():
            f=lab.probe(root/k,items,name)
            assert f['meta'][2]['n']>=963
            a,b=f['meta'][2]['mask'],lab.seed(name)
            assert int(a,16)&int(b,16)==int(b,16)
            assert all(x['base']==x['end']for x in f['data'])
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
