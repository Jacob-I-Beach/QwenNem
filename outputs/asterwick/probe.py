"""CPU-only exposed follow-up. Requires the same NumPy version as pilot.py."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pilot as p
from score import read, sha, check

np = p.np


def cycle(seed):
    rng = np.random.default_rng(seed)
    ops, labels = p.sequences(4)
    start = p.initial(labels[0])
    n = len(ops)
    matrices = rng.normal(0,.35,(3,p.W,p.W))
    head = rng.normal(0,.35,(p.W,4))
    opt = p.Adam([matrices,head], .02)
    for step in range(600):
        length = step % 4 + 1
        states = p.forward(ops[:,:length], start, matrices)
        error = p.probabilities(states[-1] @ head)
        error[np.arange(n),labels[length]] -= 1
        error /= n
        dh = states[-1].T @ error
        dm = np.zeros_like(matrices)
        carry = error @ head.T
        for t in range(length-1,-1,-1):
            grad = carry * (1 - states[t+1]**2)
            for k in range(3):
                mask = ops[:,t] == k
                dm[k] += states[t][mask].T @ grad[mask]
                carry[mask] = grad[mask] @ matrices[k].T
        opt.update(dm,dh)
    return matrices, head


def run():
    before = read(p.ROOT/'predictions.json')
    out = dict(registered=sha(p.ROOT/'followup.md'),source=sha(Path(__file__)),
               parent=sha(p.ROOT/'predictions.json'),lengths=[],packets={})
    data = [p.sequences(i) for i in range(1,9)]
    for seed in p.SEEDS:
        for recipe in ('final','steps','cycle'):
            matrices,head = cycle(seed) if recipe=='cycle' else p.fit_recurrence(seed,recipe=='steps')
            traces = [p.digits((p.forward(ops,p.initial(y[0]),matrices)[-1] @ head).argmax(axis=-1))
                      for ops,y in data]
            if recipe!='cycle':
                original=next(r for r in before['recurrence'] if r['seed']==seed and r['objective']==recipe)
                check(traces[6]==original['normal'] and traces[3]==original['train'],'refit mismatch')
            out['lengths'].append(dict(seed=seed,recipe=recipe,traces=traces))
    for kind,section in before['communication'].items():
        out['packets'][kind]=[]
        for trial in section['trials']:
            pred=trial['paired']
            wire=bytes(int(pred[k:k+4],4) for k in range(0,len(pred),4))
            out['packets'][kind].append(list(wire))
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    check(not args.out.exists(),'Use a new file')
    data=run()
    with args.out.open('x',encoding='utf8',newline='\n')as dest:
        json.dump(data,dest,indent=1)
        dest.write('\n')
    print('All ten original fits matched their length-four and length-seven predictions.')
