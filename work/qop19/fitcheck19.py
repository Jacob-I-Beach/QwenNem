"""After fitting, measure the realized Q8 update on its own training prompts. No selection or refitting."""
from paths19 import *
import learn19 as fit
def plan():
    return freeze(OUT/'fitcheck-plan.json',dict(why='The development records left the correct-versus-alternative ranking unchanged. Check that the combined Q8 update changes first-token behavior in the inference path used during fitting and distinguish a poor local update from limited transfer. Diagnostic only, no tuning.',training=sha(OUT/'development.json'),models=sha(OUT/'fits.json'),driver=sha(H/'fitcheck19.py')))
def run():
    print(plan(),flush=True)
    f=fit.tap;f.st.ROOT_BENCH=H/'capture'
    data=read(OUT/'development.json')['train']
    base=read(OUT/'train-capture.json')['scores']
    with f.st.reserve('fitcheck')as root:
        scores={}
        for key in ('noop','both'):
            p=f.invoke(root,key,data,binding=fit.binding(key))
            v=f.load(p);assert [q['id']for q in v]==[r['id']for r in data]
            scores[key]=dict(score=fit.score(v),rows=v,receipt=read(p/'receipt.json'))
            if key=='noop':assert v==base
            print(key,{k:a for k,a in scores[key]['score'].items()if k!='margins'},flush=True)
        save(OUT/'fitcheck.json',scores)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
