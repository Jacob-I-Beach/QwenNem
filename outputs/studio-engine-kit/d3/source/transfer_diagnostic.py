"""Secondary nonlinear replay. No gradients, model changes, tuning or new test material."""
import course,math
from local import *
import fit as train
import export as ex
from fit import torch,F
import numpy as np
def check():
    halt()
    import psutil
    if any((x.info['name']or'').lower() in ('rocketleague.exe','ordered.exe','reader.exe','rustingstrata.exe','qwen studio.exe')for x in psutil.process_iter(['name'])):raise RuntimeError('Competing application')
    for key,h in read(ROOT/'d3-plan.json')['files'].items():require(ROOT/key,h)
    require(RUN/'train/index.jsonl',read(RUN/'train/receipt.json')['index'])
    assert read(ROOT/'control.json')['ok']
    assert read(ROOT/'after-run.json')['removed']
def load(model,tag):
    snapshot=read(ROOT/(tag+'-step.json'))
    p=ROOT/(tag+'.safetensors');require(p,snapshot['sha'])
    weights=train.load_file(str(p),device='cuda')
    model.magnitude=snapshot['dose']
    model.params={k:(weights[k+'.left'],weights[k+'.right']) for k in model.paths}
    view=EXPORTS/tag
    info=read(ROOT/'exports.json')[tag]
    require(view/'side.q8',info['total']['sha'])
    assert read(view/'binding.json')==read(zero/'binding.json')
    order=np.array(read(D1/'match.json')['order']);reverse=np.argsort(order)
    with (zero/'side.q8').open('rb')as old,(view/'side.q8').open('rb')as new:
        binding=read(zero/'binding.json')['tensors']
        for k,orig in model.paths.items():
            record=binding[orig];x=record['offset'];n=record['span']
            old.seek(x);new.seek(x)
            delta=ex.value(new.read(n))-ex.value(old.read(n))
            u=delta.reshape(tuple(model.dense[k].shape))
            if '.ssm_out.'in orig:
                u=u.reshape(u.shape[0],32,128)[:,reverse,:].reshape(u.shape)
                assert np.array_equal(u.reshape(u.shape[0],32,128)[:,order,:].reshape(delta.shape),delta)
            tensor=torch.from_numpy(np.ascontiguousarray(u)).to('cuda')
            model.dense[k].copy_(tensor)
            a,b=model.params[k]
            full=(a*model.magnitude)@b
            report=info['matrices'][orig]
            for v,target in [(float(tensor.square().sum()),'actual2'),(float(full.square().sum()),'desired2'),(float((full*tensor).sum()),'dot')]:
                assert math.isclose(v,report[target],rel_tol=2.e-4,abs_tol=2.e-8),(orig,target,v,report[target])
def run(model,states,variant,mode):
    model.mode=mode
    results=[]
    for i,r in enumerate(states.rows):
        halt()
        a=r['spans'][0][0];x=states.get(i,31)[:a]
        out=model.advance(x,32,39,grad=False)
        s=model.pair(out).float()
        pos=course.TOKEN
        other=torch.cat([s[:pos],s[pos+1:]])
        logit=float(s[pos])
        results.append(dict(id=r['id'],top=int(s.argmax()),gap=logit-float(other.max()),log_odds=logit-float(torch.logsumexp(other,0))))
        if (i+1)%8==0:log('nonlinear',variant,i+1)
    return results
@torch.no_grad()
def main():
    check()
    model=train.Experiment()
    states=train.parent.States(RUN/'train')
    assert len(states.rows)==32
    baseline=run(model,states,'base','off')
    delta=max(abs(r['log_odds']-a)for r,a in zip(baseline,read(ROOT/'fit.json')['score'],strict=True))
    assert delta<.0001,delta
    result=dict(base=baseline)
    log('reproduced',delta)
    for arm in ('varied','single'):
        load(model,arm)
        for kind,mode in [('factor','factors'),('quantized','grad')]:
            result[arm+'-'+kind]=run(model,states,arm+'-'+kind,mode)
            write(ROOT/'nonlinear.json',result)
    log('completed',len(result))
if __name__=='__main__':main()
