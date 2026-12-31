"""Optional CPU refit. Requires NumPy. No desktop runtime, remote calls or project files."""
from itertools import product
from pathlib import Path
import argparse
import hashlib
import json
import os
import platform

for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS',
            'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
import numpy as np

ROOT = Path(__file__).resolve().parent
SEEDS = (11, 23, 37, 53, 71)
W = 8


def require(cond, why):
    if not cond:
        raise ValueError(why)


def digits(pred):
    return ''.join(map(str, np.asarray(pred, dtype=int).ravel()))


def probabilities(scores):
    ex = np.exp(scores - scores.max(axis=-1, keepdims=True))
    return ex / ex.sum(axis=-1, keepdims=True)


class Adam:
    def __init__(self, params, rate):
        self.params, self.rate, self.n = params, rate, 0
        self.m, self.v = [[np.zeros_like(a) for a in params] for _ in range(2)]

    def update(self, *grads):
        require(len(grads) == len(self.params), 'gradient count')
        self.n += 1
        for p, m, v, g in zip(self.params, self.m, self.v, grads):
            require(p.shape == g.shape and np.isfinite(g).all(), 'gradient')
            m *= 0.9
            m += 0.1 * g
            v *= 0.999
            v += 0.001 * g * g
            p -= self.rate * (m / (1 - 0.9**self.n)) / (np.sqrt(v / (1 - 0.999**self.n)) + 1e-8)


def one_hot(data):
    return np.eye(4)[data].reshape(len(data), 16)


def fit_pair(data, seed, binary):
    rng = np.random.default_rng(seed)
    a, b = rng.normal(0, .28, (16, W)), rng.normal(0, .28, (W, 16))
    opt = Adam([a, b], .03)
    x = one_hot(data)
    for _ in range(800):
        h = np.tanh(x @ a)
        msg = np.where(h >= 0, 1., -1.) if binary else h
        p = probabilities((msg @ b).reshape(-1, 4, 4))
        dy = (p.reshape(-1, 16) - x) / (4 * len(x))
        # Straight-through estimator for sign. The analogue route uses exact tanh gradients.
        opt.update(x.T @ ((dy @ b.T) * (1 - h*h)), msg.T @ dy)
    return a, b


def wire(x, binary):
    if binary:
        payload = np.packbits(x >= 0, axis=1)
        require(payload.shape == (len(x), 1), 'one byte')
        return np.unpackbits(payload, axis=1) * 2.0 - 1.0
    # Include rounding to the transmitted representation.
    return x.astype(np.float32).astype(float)


def predict(msg, receiver):
    return digits((msg @ receiver).reshape(-1, 4, 4).argmax(axis=-1))


def calibration(source, target):
    return np.linalg.lstsq(np.column_stack([source, np.ones(len(source))]), target, rcond=None)[0]


def apply_bridge(x, mapping):
    return wire(np.column_stack([x, np.ones(len(x))]) @ mapping, False)


def communication():
    all_rows = np.array(list(product(range(4), repeat=4)))
    unseen = all_rows.sum(axis=1) % 4 == 0
    train, test = all_rows[~unseen], all_rows[unseen]
    out = {}
    for kind in ('binary', 'float32'):
        binary = kind == 'binary'
        trials, codes, heads = [], [], []
        for seed in SEEDS:
            enc, dec = fit_pair(train, seed, binary)
            msg = wire(np.tanh(one_hot(all_rows) @ enc), binary)
            alt = wire(np.tanh(one_hot((test+1) % 4) @ enc), binary)
            zero = np.zeros_like(msg[unseen])
            # Zero denotes no signal at the receiver. It is not a legal sign code.
            trials.append(dict(seed=seed, train=predict(msg[~unseen], dec),
                               paired=predict(msg[unseen], dec), zero=predict(zero, dec),
                               changed=predict(alt, dec), unique=len(np.unique(msg, axis=0))))
            codes.append(msg)
            heads.append(dec)
        pairs = []
        if not binary:
            maps = {(i,j): calibration(codes[i][~unseen], codes[j][~unseen])
                    for i in range(len(SEEDS)) for j in range(len(SEEDS)) if i != j}
        for i,j in product(range(len(SEEDS)), repeat=2):
            if i == j:
                continue
            src, dst = codes[i][unseen], heads[j]
            rec = dict(sender=SEEDS[i], receiver=SEEDS[j], raw=predict(src,dst))
            if not binary:
                direct = apply_bridge(src, maps[i,j])
                pivot = (apply_bridge(apply_bridge(src, maps[i,0]), maps[0,j]) if i and j else direct)
                rec.update(direct=predict(direct,dst), pivot=predict(pivot,dst))
            pairs.append(rec)
        out[kind] = dict(trials=trials, pairs=pairs)
    return out


def sequences(length):
    ops = np.repeat(np.array(list(product(range(3), repeat=length))), 4, axis=0)
    start = np.arange(len(ops)) % 4
    labels = [start]
    moves = np.array([[0,1,2,3], [1,2,3,0], [1,0,2,3]])
    for action in ops.T:
        labels.append(moves[action, labels[-1]])
    return ops, np.array(labels)


def initial(labels):
    return np.eye(W)[labels] - np.eye(W)[labels+4]


def forward(ops, start, matrices):
    states = [start]
    for action in ops.T:
        step = np.empty_like(start)
        for k in range(3):
            mask = action == k
            step[mask] = np.tanh(states[-1][mask] @ matrices[k])
        states.append(step)
    return states


def fit_recurrence(seed, dense):
    rng = np.random.default_rng(seed)
    ops, labels = sequences(4)
    start = initial(labels[0])
    n = len(ops)
    matrices = rng.normal(0, .35, (3,W,W))
    head = rng.normal(0, .35, (W,4))
    opt = Adam([matrices, head], .02)
    for _ in range(600):
        states = forward(ops, start, matrices)
        dm, dh, carry = np.zeros_like(matrices), np.zeros_like(head), np.zeros_like(start)
        for t in range(3,-1,-1):
            h = states[t+1]
            if dense or t == 3:
                scores = probabilities(h @ head)
                scores[np.arange(n), labels[t+1]] -= 1
                scores /= n * (4 if dense else 1)
                dh += h.T @ scores
                carry += scores @ head.T
            grad = carry * (1 - h*h)
            for k in range(3):
                mask = ops[:,t] == k
                dm[k] += states[t][mask].T @ grad[mask]
                carry[mask] = grad[mask] @ matrices[k].T
        opt.update(dm,dh)
    return matrices, head


def recurrence():
    ops, labels = sequences(7)
    train, train_labels = sequences(4)
    donor = (np.arange(len(ops))//4)*4 + (labels[0]+1)%4
    require(np.array_equal(ops[donor],ops) and np.all(labels[-1,donor] != labels[-1]), 'swap')
    rows = []
    for seed,dense in product(SEEDS,(False,True)):
        matrices, head = fit_recurrence(seed,dense)
        def readout(h):
            return digits((h @ head).argmax(axis=1))
        prefix = forward(ops[:,:4], initial(labels[0]), matrices)[-1]
        def finish(state):
            return readout(forward(ops[:,4:], state, matrices)[-1])
        rows.append(dict(seed=seed, objective='steps' if dense else 'final',
                         train=readout(forward(train,initial(train_labels[0]),matrices)[-1]),
                         normal=finish(prefix), early=readout(prefix),
                         reset=finish(np.zeros_like(prefix)), swap=finish(prefix[donor])))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',required=True,type=Path)
    args = parser.parse_args()
    require(not args.out.exists(), 'Choose a new output file')
    result = dict(python=platform.python_version(),numpy=np.__version__,seeds=SEEDS,
                  source=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  protocol=hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest(),
                  communication=communication(),recurrence=recurrence())
    with args.out.open('x',encoding='utf8',newline='\n')as f:
        json.dump(result,f,indent=1)
        f.write('\n')
    print('Completed two synthetic CPU experiments for five fixed seeds.')


if __name__ == '__main__':
    main()
