"""Factorial from-scratch experiment on local representations and unseen within-record layouts."""
import argparse
import hashlib
from pathlib import Path
import time

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from corpus import RESULT, dump
import rooms_base as base


SEEDS=(1201,1319,1451,1597,1723)
ARMS=('standard','one','two','equal','learned','position','content')


class Model(base.Model):
    def __init__(self,arm):
        super().__init__(64,4,2,neighbors=arm in ('one','two'),lag=2 if arm=='two' else 1)
        self.arm=arm
        if arm=='learned': self.gate=nn.Parameter(torch.ones(3))
        elif arm=='equal': self.register_buffer('gate',torch.ones(3))
        elif arm in ('position','content'):
            self.selector=nn.Linear(192,3)
            nn.init.zeros_(self.selector.weight); nn.init.zeros_(self.selector.bias)

    def forward(self,tokens):
        if self.arm not in ('learned','equal','position','content'): return super().forward(tokens)
        x=self.token(tokens)
        past1=F.pad(x[:,:-1],(0,0,1,0)); past2=F.pad(x[:,:-2],(0,0,min(2,x.size(1)),0))
        pos=self.position(torch.arange(tokens.size(1),device=tokens.device))
        if self.arm in ('learned','equal'):
            w=F.normalize(self.gate,dim=0); x=w[0]*x+w[1]*past1+w[2]*past2
        else:
            if self.arm=='content': features=(x,past1,past2)
            else:
                p=pos.unsqueeze(0).expand_as(x); features=(p,F.pad(p[:,:-1],(0,0,1,0)),F.pad(p[:,:-2],(0,0,min(2,p.size(1)),0)))
            w=F.normalize(self.selector(torch.cat(features,dim=-1)).softmax(-1),dim=-1)
            x=w[:,:,0:1]*x+w[:,:,1:2]*past1+w[:,:,2:3]*past2
        x=x+pos
        return F.linear(self.norm(self.blocks(x)),self.token.weight)


def layout(rows,first,second,key_last):
    out=rows.copy()
    if first==2: out[...,[2,3]]=rows[...,[3,2]]
    if second==2: out[...,[6,7]]=rows[...,[7,6]]
    if key_last: out[...,[12,13]]=rows[...,[13,12]]
    return out


def evaluation(raw):
    results={}
    for i,j in ((1,1),(2,2),(1,2),(2,1)):
        for key in (0,1):
            a=layout(raw,i,j,key)
            for row in a[1]:
                f={}
                for start,d in ((1,i),(5,j)):
                    left=[start,start+(2 if d==1 else 1)]; right=[k+d for k in left]
                    f.update(zip(row[left],row[right]))
                assert f[row[13 if key else 12]]==row[14]
            results[f'{i}{j}-q{key}']=torch.from_numpy(a.astype(np.int64))
    return results


def study(arm,seeds,threads=2,split_seed=550941,destination='locality'):
    torch.set_num_threads(threads)
    base.SPLIT_SEED=split_seed
    pools=base.split_worlds()
    ev=evaluation(base.evaluation_rows(pools['test'],len(pools['test']),'test'))
    folder=RESULT/destination; folder.mkdir(exist_ok=True,parents=True)
    for seed in seeds:
        out=folder/f'{seed}-{arm}.json'
        if out.exists(): raise FileExistsError(out)
        torch.manual_seed(seed); model=Model(arm)
        init=hashlib.sha256()
        for name,p in model.named_parameters():
            if name!='gate' and not name.startswith('selector.'): init.update(p.detach().numpy().tobytes())
        opt=torch.optim.AdamW(model.parameters(),lr=.002,betas=(.9,.98),weight_decay=.01)
        digest=hashlib.sha256(); started=time.perf_counter()
        for block in range(128):
            rows,orders=base.training_block(pools['train'],32,32,seed,block,'shortcut')
            family=np.random.default_rng([seed,block,524]).permutation(np.tile(np.arange(4),len(rows)//16)).repeat(4)
            for k in range(4):
                mask=family==k; rows[mask]=layout(rows[mask],1+k//2,1+k//2,k%2)
                assert np.mean(rows[mask,10]==rows[mask,14])==.75
            batches=rows[orders['shuffle']]; digest.update(batches.astype('<i2').tobytes())
            for b in torch.from_numpy(batches.astype(np.int64)):
                opt.zero_grad(set_to_none=True); logits=model(b[:,:-1]); loss=F.cross_entropy(logits.flatten(0,1),b[:,1:].reshape(-1)); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(),1); opt.step()
        metrics={k:base.evaluate(model,v,torch.device('cpu')) for k,v in ev.items()}
        minimum=min(v['conflict_acc'] for k,v in metrics.items() if k[:2] in ('12','21'))
        row={'seed':seed,'arm':arm,'shared_init_sha256':init.hexdigest(),'corpus_sha256':digest.hexdigest(),
             'step':4096,'tokens':1966080,'n_test_worlds':1188,'params':sum(p.numel() for p in model.parameters()),
             'weights':F.normalize(model.gate,dim=0).detach().tolist() if arm in ('learned','equal') else None,
             'worst_novel':minimum,'metrics':metrics,'seconds':time.perf_counter()-started}
        dump(out,row)
        print(f'{arm} seed {seed} minimum {minimum:.4f} elapsed {row["seconds"]:.1f}s',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('arms',choices=ARMS,nargs='+'); p.add_argument('--threads',type=int,default=2); p.add_argument('--successor',action='store_true'); a=p.parse_args()
    for arm in a.arms:
        if a.successor: study(arm,(1811,1931,2027,2131,2251),a.threads,906221,'locality-successor')
        else: study(arm,SEEDS,a.threads)
