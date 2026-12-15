"""Fit rank-four final-mixer residuals using the actual quantized student's hidden states."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="2";os.environ["OMP_NUM_THREADS"]="2";os.environ["MKL_NUM_THREADS"]="2"
from collections import Counter
from pathlib import Path
import argparse
import json
import numpy as np
from study import HERE,OUT,TARGET,put,get,sha,weights_setup
from prepare_data import readlines

D,H,L,RANK=8192,2048,256,4
SHAPE=D+L+D+H
EPOCHS=(1,3,6,12)

def sigmoid(x):
    return 1/(1+np.exp(-np.clip(x,-60,60)))

class Data:
    def __init__(self,groups):
        samples={};features=[];positions=[];weights={}
        dtype=np.dtype([("id","<u4"),("row","<f4",(H,))])
        for group in groups:
            rows=readlines(HERE/"prepared"/(group+".jsonl"))
            for r in rows:
                if r["id"] in samples:raise ValueError("Repeated sample ID")
                samples[r["id"]]=r
            folder=HERE/"captures"/group;meta=get(folder/"complete.json")
            x=np.memmap(folder/"features.f32",mode="r",dtype="<f4",shape=(meta["positions"],SHAPE))
            pos=readlines(folder/"positions.jsonl");assert len(pos)==len(x)
            features.append(x);positions+=pos
            for v in np.fromfile(folder/"output-rows.bin",dtype=dtype):
                k=int(v["id"]);row=v["row"]
                if k in weights:assert np.array_equal(weights[k],row)
                else:weights[k]=row
        self.samples=samples;self.pos=positions;self.x=np.concatenate(features)
        self.ids=np.array([p["id"] for p in positions]);self.y=np.array([p["target"] for p in positions])
        self.splits=np.array([samples[k]["split"] for k in self.ids]); self.families=np.array([samples[k]["family"] for k in self.ids])
        token_ids=sorted(weights);self.head=np.stack([weights[i] for i in token_ids])
        lookup={v:i for i,v in enumerate(token_ids)}
        K=max(len(p["ids"]) for p in positions);n=len(positions)
        self.index=np.zeros((n,K),dtype=np.int32);self.base=np.full((n,K),-1e5,dtype=np.float32)
        self.col=[];self.tail=[];self.z=[]
        for i,p in enumerate(positions):
            k=len(p["ids"]);self.index[i,:k]=[lookup[v] for v in p["ids"]];self.base[i,:k]=p["base"]
            self.col.append(p["ids"].index(p["target"]));self.tail.append(p["tail_log_z"]);self.z.append(p["log_z"])
        self.col=np.array(self.col);self.tail=np.array(self.tail,dtype=np.float32);self.z=np.array(self.z,dtype=np.float32)
        self.train=np.flatnonzero(self.splits=="train");self.val=np.flatnonzero(self.splits=="validation")
        assert len(self.train)>0 and len(self.val)>0
        self.rms=np.maximum(.25,np.sqrt(np.mean(self.x[self.train,D:D+L]**2,axis=0))).astype("f")
        self.weight=np.ones(n,dtype=np.float32)
        for ix in (self.train,self.val):
            per=Counter(self.ids[ix]);fam=Counter(samples[k]["family"] for k in per)
            w=np.array([1/(per[self.ids[i]]*fam[self.families[i]]) for i in ix])
            self.weight[ix]=(w/w.mean()).astype("f")
        self.base_probs=np.exp(self.base-self.z[:,None])
        assert np.isfinite(self.x).all() and np.isfinite(self.head).all()
        native_h=self.x[:,-H:]
        recon=(self.x[:,:D].reshape(-1,4,H)*sigmoid(self.x[:,D+L:D+L+D]).reshape(-1,4,H)).mean(1)
        self.max_mix_error=float(np.max(np.abs(recon-native_h)))
        assert self.max_mix_error<0.001, self.max_mix_error
        self.zero_native_error=float(np.max(abs(self.z-self.base[np.arange(n),self.col]-np.array([p["nll"] for p in positions]))))
        assert self.zero_native_error<1e-4

    def batch(self,ix,A,B,grad):
        x=self.x[ix,:D]; lo=self.x[ix,D:D+L]/self.rms; base_g=self.x[ix,D+L:D+L+D]
        u=lo@A.T;delta=u@B.T
        sig=sigmoid(base_g+delta)
        dh=(x*(sig-sigmoid(base_g))).reshape(-1,4,H).mean(axis=1)
        head=self.head[self.index[ix]]
        scores=self.base[ix]+np.einsum("bkh,bh->bk",head,dh,optimize=False)
        tail=self.tail[ix];peak=np.maximum(scores.max(axis=1),tail)
        sums=np.exp(scores-peak[:,None]).sum(axis=1)+np.exp(tail-peak)
        z=peak+np.log(sums)
        j=np.arange(len(ix));nll=z-scores[j,self.col[ix]];w=self.weight[ix]
        if not grad:return nll
        anchor=.3
        # Preserve 30% of the original distribution in this surrogate loss, including its tail mass.
        p=np.exp(scores-z[:,None]);ds=p-anchor*self.base_probs[ix];ds[j,self.col[ix]]-=1-anchor
        ds*=w[:,None]/len(ix)
        grad_h=np.einsum("bk,bkh->bh",ds,head,optimize=False)
        grad_g=(grad_h[:,None,:]*x.reshape(-1,4,H)*.25).reshape(-1,D)*sig*(1-sig)
        grad_g+=.04*delta*(w[:,None]/(D*len(ix)))
        return nll, (grad_g@B).T@lo,grad_g.T@u

    def measure(self,ix,A,B):
        ns=np.concatenate([self.batch(ix[j:j+24],A,B,False) for j in range(0,len(ix),24)])
        return float(np.average(ns,weights=self.weight[ix]))

def merged(delta,raw):
    src=np.frombuffer(raw,dtype=np.uint8).reshape(D,L//32,34)
    old=src[:,:,:2].copy().view("<f2").reshape(D,L//32,1).astype('f')
    codes=src[:,:,2:].copy().view('i1').astype('f')
    w=codes*old;new=w+delta.reshape(D,L//32,32)
    fixed=np.clip(np.rint(new/np.where(old==0,1,old)),-128,127)
    new_scale=(np.max(abs(new),axis=2,keepdims=True)/127).astype('<f2').astype('f')
    rebuilt=np.clip(np.rint(new/np.where(new_scale==0,1,new_scale)),-127,127)
    use=np.sum((fixed*old-new)**2,axis=2,keepdims=True)>np.sum((rebuilt*new_scale-new)**2,axis=2,keepdims=True)
    sc=np.where(use,new_scale,old); q=np.where(use,rebuilt,fixed).astype('i1')
    data=src.copy();data[:,:,:2]=sc.astype('<f2').view('u1').reshape(D,L//32,2);data[:,:,2:]=q.view('u1')
    err=float(np.linalg.norm(q*sc-new)/max(np.linalg.norm(delta),1e-9))
    return data.tobytes(),{"relative_update_norm":float(np.linalg.norm(delta)/np.linalg.norm(w)),
        "relative_quantization_error_to_update":err,"changed_codes":int(np.count_nonzero(q!=codes)),
        "changed_scale_blocks":int(np.count_nonzero(sc!=old)),"changed_bytes":int(np.count_nonzero(src!=data))}

def run(groups):
    fit=HERE/"fit";fit.mkdir(exist_ok=True)
    d=Data(groups);rng=np.random.default_rng(410623);A=rng.normal(0,1/np.sqrt(L),size=(RANK,L)).astype('f');B=np.zeros((D,RANK),dtype='f')
    original_A=A.copy();original_B=B.copy()
    base_tr=d.measure(d.train,A,B);base_va=d.measure(d.val,A,B)
    native_val=float(np.average(np.array([p["nll"] for p in d.pos])[d.val],weights=d.weight[d.val]))
    assert abs(base_va-native_val)<1e-4
    # Numerical check on the target loss gradient direction at the unchanged student.
    idx=d.train[:min(18,len(d.train))]
    _,_,gb=d.batch(idx,A,B,True)
    direction=gb/(np.linalg.norm(gb)+1e-8)
    ep=.025
    numerical=float(np.mean(d.weight[idx]*(d.batch(idx,A,B+ep*direction,False)-d.batch(idx,A,B-ep*direction,False)))/(2*ep))*.7
    analytic=float((gb*direction).sum())
    assert abs(numerical-analytic)<.04*abs(analytic)+.00015,(numerical,analytic)
    first_purity=sha(HERE/"prepared"/(groups[0]+".jsonl"))
    ma=np.zeros_like(A);va=np.zeros_like(A);mb=np.zeros_like(B);vb=np.zeros_like(B);step=0;history=[]
    best=None
    for epoch in range(1,max(EPOCHS)+1):
        order=rng.permutation(d.train)
        for j in range(0,len(order),24):
            ids=order[j:j+24];step+=1
            loss,ga,gb=d.batch(ids,A,B,True)
            norm=float(np.sqrt(np.sum(ga**2)+np.sum(gb**2)));clip=min(1,.75/max(norm,1e-12))
            for param,g,m,v,lr in ((A,ga,ma,va,.0015),(B,gb,mb,vb,.003)):
                g=g*clip;m*=.9;m+=.1*g;v*=.99;v+=.01*g*g
                param*=1-lr*.002
                param-=lr*(m/(1-.9**step))/(np.sqrt(v/(1-.99**step))+1e-8)
        if epoch in EPOCHS:
            tr=d.measure(d.train,A,B);val=d.measure(d.val,A,B)
            history.append({"epoch":epoch,"train_nll":tr,"validation_nll":val})
            print("epoch",epoch,"weighted surrogate",tr,val,flush=True)
            if best is None or val<best[0]:best=(val,epoch,A.copy(),B.copy())
    assert best and np.any(best[3]!=0)
    _,ep,a,b=best;A_native=a/d.rms[None,:]
    np.savez(fit/"factors.npz",A=A_native,B=b)
    base,info=weights_setup();zero,zero_stats=merged(np.zeros((D,L),dtype='f'),base)
    assert zero==base,zero_stats
    export={}
    for value in (.25,.5,1.0):
        name={.25:"quarter",.5:"half",1.:"full"}[value]
        blob,stats=merged((b@A_native)*value,base)
        path=fit/name;path.mkdir(exist_ok=True);tensor=path/"mixer.q8";tensor.write_bytes(blob)
        put(path/"binding.json",{"format":"same-layout-gguf-v1","source":"mixer.q8","tensors":{TARGET:{
            "offset":0,"span":len(blob),"dims":info["shape_gguf"],"ty":8}}})
        assert stats["changed_bytes"]>0
        export[name]={"scale":value,"sha256":sha(tensor),**stats}
    vals=[v for v in d.samples.values() if v["split"]=="validation"]
    (fit/"validation.jsonl").write_text("".join(json.dumps(v,ensure_ascii=False)+"\n" for v in vals),encoding="utf-8")
    data={"groups":groups,"examples":len(d.samples),"families":len(set(d.families)),"train_rows":len(d.train),"validation_rows":len(d.val),
          "train_examples":sum(v["split"]=="train" for v in d.samples.values()),"validation_examples":len(vals),
          "input_sources":{g:sha(HERE/"prepared"/(g+".jsonl")) for g in groups},"base_train_nll":base_tr,"base_validation_nll":base_va,
          "native_baseline_loss_crosscheck":native_val,"max_mix_reconstruction_error":d.max_mix_error,"analytic_gradient":analytic,
          "numerical_gradient":numerical,"rank":RANK,"trainable_parameters":RANK*(D+L),"steps":step,"history":history,
          "selected_epoch":ep,"exports":export,"optimizer":"AdamW with global gradient clipping; fixed 30% baseline-distribution anchor in the top-token surrogate; actual native scoring follows",
          "scope":"One final internal mixing projection; the other model tensors are frozen."}
    put(OUT/"training.json",data); print("Produced three Q8 export scales",flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("groups",nargs="+");args=p.parse_args();run(args.groups)
