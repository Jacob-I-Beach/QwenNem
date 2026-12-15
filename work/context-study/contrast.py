"""Matched factorial training data with rowwise and counterfactual answer losses."""
import argparse
import hashlib
import time

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from corpus import RESULT,dump
import rooms_base as base
from locality import Model,evaluation,layout

ARMS=('plain','rowwise','paired','sham'); SEEDS=(3011,3121,3251,3371,3491)


def study(arm,threads):
    torch.set_num_threads(threads); base.SPLIT_SEED=772159; pools=base.split_worlds()
    ev=evaluation(base.evaluation_rows(pools['test'],len(pools['test']),'test'))
    folder=RESULT/'contrast'; folder.mkdir(parents=True,exist_ok=True)
    for seed in SEEDS:
        dest=folder/f'{seed}-{arm}.json'
        if dest.exists(): raise FileExistsError(dest)
        torch.manual_seed(seed); model=Model('equal'); opt=torch.optim.AdamW(model.parameters(),lr=.002,betas=(.9,.98),weight_decay=.01)
        init=hashlib.sha256(); canonical=hashlib.sha256(); steps_digest=hashlib.sha256(); start=time.perf_counter()
        for p in model.parameters(): init.update(p.detach().numpy().tobytes())
        for block in range(128):
            rows,orders=base.training_block(pools['train'],32,32,seed,block,'shortcut'); groups=len(rows)//4; half=groups//2
            partner=orders['matched'].reshape(groups,4)[:,1]//4
            rng=np.random.default_rng([714,seed,block]); family=np.empty(groups,dtype=int); family[:half]=rng.permutation(np.tile(np.arange(4),half//4)); family[partner[:half]]=family[:half]
            family=family.repeat(4)
            for k in range(4):
                m=family==k; rows[m]=layout(rows[m],1+k//2,1+k//2,k%2)
            canonical.update(rows.astype('<i2').tobytes()); order=orders['matched' if arm=='sham' else 'paired']; ordered=rows[order]
            assert np.array_equal(rows[orders['paired']][...,[10,14]],rows[orders['matched']][...,[10,14]])
            assert np.array_equal(family[orders['paired']],family[orders['matched']]); steps_digest.update(ordered.astype('<i2').tobytes())
            for batch in torch.from_numpy(ordered.astype(np.int64)):
                opt.zero_grad(set_to_none=True); z=model(batch[:,:-1]); lm=F.cross_entropy(z.flatten(0,1),batch[:,1:].reshape(-1)); loss=lm
                if arm!='plain':
                    P=z[::4,base.TARGET_POS-1]; Q=z[1::4,base.TARGET_POS-1]; a=batch[::4,base.TARGET_POS]; b=batch[1::4,base.TARGET_POS]; idx=torch.arange(len(a))
                    da=P[idx,a]-P[idx,b]; db=Q[idx,a]-Q[idx,b]
                    aux=(F.softplus(-da)+F.softplus(db)).mean()/2 if arm=='rowwise' else F.softplus(-(da-db)/2).mean()
                    loss=.5*lm+.5*aux
                loss.backward(); nn.utils.clip_grad_norm_(model.parameters(),1); opt.step()
        metrics={k:base.evaluate(model,v,torch.device('cpu')) for k,v in ev.items()}; minimum=min(v['conflict_acc'] for k,v in metrics.items() if k[:2] in ('12','21'))
        row={'seed':seed,'arm':arm,'shared_init_sha256':init.hexdigest(),'corpus_sha256':canonical.hexdigest(),'ordered_sha256':steps_digest.hexdigest(),
             'step':4096,'tokens':1966080,'n_test_worlds':1188,'params':sum(p.numel() for p in model.parameters()),'worst_novel':minimum,'metrics':metrics,'seconds':time.perf_counter()-start}
        dump(dest,row); print(arm,seed,round(minimum,4),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('arms',nargs='+',choices=ARMS); p.add_argument('--threads',type=int,default=2); a=p.parse_args()
    for arm in a.arms: study(arm,a.threads)
