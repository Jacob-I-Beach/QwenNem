"""Post-selection attribution of projected update contributions. No new fitting."""
from native import *
import statistics
def plan():
    keys=read(zero/'binding.json')['tensors']
    trial=read(ROOT/'step.json')
    slopes={v['key']:-v['predicted_slope']for v in trial['shape'].values()}
    return dict(group={k:('lower' if int(k.split('.')[1])<36 else'upper')for k in keys},
       projection={x:sum(v for k,v in slopes.items()if (int(k.split('.')[1])<36)==(x=='lower'))/sum(slopes.values()) for x in ('lower','upper')},
       hypothesis='After looking at the gradient and the combined loss, estimate the share attributable to each half of the eight-block change. Compare signed reductions in macro NLL, not generated answers. Retain the original bytes everywhere outside the tested half, including the opposite half. The interaction is the combined reduction minus both separate reductions. Secondary, no tuning or behavioral selection.')
def build(spec):
    view=EXPORTS/'adaptive'
    desired=read(ROOT/'export.json')['adaptive']['total']['sha']
    require(view/'side.q8',desired)
    bind=read(zero/'binding.json')
    with (zero/'side.q8').open('rb')as previous,(view/'side.q8').open('rb')as changed:
        for side in ('lower','upper'):
            path=EXPORTS/side;path.mkdir(exist_ok=True)
            with (path/'side.q8').open('wb')as f:
                for k,rec in bind['tensors'].items():
                    src=changed if spec['group'][k]==side else previous
                    src.seek(rec['offset']);blob=src.read(rec['span'])
                    assert len(blob)==rec['span']
                    f.seek(rec['offset']);f.write(blob)
            write(path/'binding.json',bind)
def evaluate(arm):
    return submit('split-'+arm,[dict(v,d2_score=True)for v in inputs()],binding=EXPORTS/arm)
if __name__=='__main__':
    p=plan();path=ROOT/'split-plan.json'
    if not path.exists():write(path,p)
    assert read(path)==p
    print('prior',digest(p),p['projection'],flush=True)
    if sys.argv[1]=='check':raise SystemExit
    build(p)
    for k in ('upper','lower','small'):evaluate(k)
    a=submit('split-back',[dict(v,d2_score=True)for v in inputs()])
    assert a==rows(RUN/'original/index.jsonl')
    log('second score rollback identical')
