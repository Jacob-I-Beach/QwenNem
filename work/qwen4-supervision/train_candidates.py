"""Fit matched rank-four weight updates with the verified R1 readout and Q8 merger."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="2";os.environ["OMP_NUM_THREADS"]="2";os.environ["MKL_NUM_THREADS"]="2"
from collections import defaultdict
import json
from pathlib import Path
import shutil
import time
from curriculum import HERE,OUT,ROOT,lines,put,rows,sha
from device import R1,study
import fit as r1
import numpy as np

def stage_tables():
    folder=HERE/"raw";meta=study.get(folder/"complete.json");pos=rows(folder/"positions.jsonl")
    assert meta["positions"]==len(pos)
    features=np.memmap(folder/"features.f32",dtype="<f4",mode="r",shape=(len(pos),r1.SHAPE))
    lookup=defaultdict(list)
    for i,r in enumerate(pos):lookup[r["id"]].append(i)
    mappings=study.get(HERE/"data/map.json");items=rows(HERE/"data/decision.jsonl")
    assert all(len(lookup[k])>0 for m in mappings.values() for k in m.values())
    quotas={r["id"]:min(8,*(len(lookup[m[r["id"]]]) for m in mappings.values())) for r in items}
    assert min(quotas.values())>=2
    for arm,m in mappings.items():
        work=HERE/"tables"/arm;dst=work/"captures/data";dst.mkdir(parents=True,exist_ok=True)
        (work/"prepared").mkdir(exist_ok=True);shutil.copyfile(HERE/"data"/(arm+".jsonl"),work/"prepared/data.jsonl")
        head=dst/"output-rows.bin"
        if not head.exists():os.link(folder/"output-rows.bin",head)
        selected=[]
        with (dst/"features.f32").open("wb") as out:
            for record in items:
                key=record["id"];ids=lookup[m[key]];n=quotas[key]
                chosen=[ids[round(j*(len(ids)-1)/(n-1))] for j in range(n)]
                assert chosen[0]==ids[0] and chosen[-1]==ids[-1] and len(set(chosen))==n
                for i in chosen:selected.append({**pos[i],"id":key});out.write(features[i].tobytes())
        lines(dst/"positions.jsonl",selected);put(dst/"complete.json",{"positions":len(selected)})
    put(HERE/"matched-positions.json",quotas)

def base_tensor():
    info=study.get(ROOT/"outputs/Qwen4-weight-transfer/lineage.json")
    with study.SOURCE.open("rb") as f:f.seek(info["source_byte_offset"]);raw=f.read(info["source_bytes"])
    from hashlib import sha256
    assert sha256(raw).hexdigest()==info["source_sha256"]
    assert r1.merged(np.zeros((r1.D,r1.L),dtype="f"),raw)[0]==raw
    return raw

def binding(folder,raw):
    folder.mkdir(parents=True,exist_ok=True);(folder/"mixer.q8").write_bytes(raw)
    put(folder/"binding.json",{"format":"same-layout-gguf-v1","source":"mixer.q8",
        "tensors":{study.TARGET:{"offset":0,"span":len(raw),"dims":[256,8192],"ty":8}}})

def train(arm,raw):
    r1.HERE=HERE/"tables"/arm
    d=r1.Data(["data"]);rng=np.random.default_rng(410623)
    A=rng.normal(0,1/np.sqrt(r1.L),size=(4,r1.L)).astype("f");B=np.zeros((r1.D,4),dtype="f")
    ma=np.zeros_like(A);va=np.zeros_like(A);mb=np.zeros_like(B);vb=np.zeros_like(B)
    baseline=d.measure(d.train,A,B);baseval=d.measure(d.val,A,B)
    ep_results=[];step=0
    for epoch in range(1,7):
        order=rng.permutation(d.train)
        for start in range(0,len(order),24):
            _,ga,gb=d.batch(order[start:start+24],A,B,True);step+=1
            norm=float(np.sqrt(np.sum(ga**2)+np.sum(gb**2)));clip=min(1.,.75/max(norm,1e-12))
            for param,grad,m,v,lr in ((A,ga,ma,va,.0015),(B,gb,mb,vb,.003)):
                grad*=clip;m*=.9;m+=.1*grad;v*=.99;v+=.01*grad*grad
                param*=1-lr*.002;param-=lr*(m/(1-.9**step))/(np.sqrt(v/(1-.99**step))+1e-8)
        ep_results.append({"epoch":epoch,"train_surrogate_nll":d.measure(d.train,A,B),"validation_surrogate_nll":d.measure(d.val,A,B)})
    merged,stats=r1.merged((B@(A/d.rms[None,:]))*.5,raw);assert stats["changed_bytes"]>0
    dest=OUT/arm;binding(dest,merged)
    np.savez_compressed(dest/"rank4.npz",A=A/d.rms[None,:],B=.5*B)
    print(arm,"steps",step,"train",baseline,"->",ep_results[-1]["train_surrogate_nll"],"Q8 bytes changed",stats["changed_bytes"],flush=True)
    return {"arm":arm,"steps":step,"positions":len(d.train),"validation_positions":len(d.val),"base_train_nll":baseline,
            "base_validation_nll":baseval,"epochs":ep_results,"merge":stats,"max_mix_reconstruction_error":d.max_mix_error,
            "native_loss_reconstruction_error":d.zero_native_error,"weight_sha256":sha(dest/"mixer.q8")}
def main():
    lock=study.get(OUT/"study-lock.json");assert sha(HERE/"data/capture.jsonl")==lock["data_sha256"]["capture.jsonl"]
    if (OUT/"candidates-lock.json").exists():raise SystemExit("Both exports are already frozen.")
    stage_tables();raw=base_tensor();binding(HERE/"original",raw)
    trainstats=[train(a,raw) for a in ("decision","final")]
    assert trainstats[0]["steps"]==trainstats[1]["steps"] and trainstats[0]["positions"]==trainstats[1]["positions"]
    checks={"unchanged":sha(HERE/"original/mixer.q8"),**{r["arm"]:r["weight_sha256"] for r in trainstats}}
    assert len(set(checks.values()))==3
    field_shards={}
    for name,expected in lock["base_lineage"].items():
        field_shards[name]=sha(study.SOURCE.parent/name)
        assert field_shards[name]==expected,"Installed GGUF shard does not match the frozen source"
    put(OUT/"training.json",trainstats)
    put(OUT/"candidates-lock.json",{"frozen_epoch":time.time(),"protocol_sha256":sha(OUT/"study-lock.json"),
        "weight_sha256":checks,"training_sha256":sha(OUT/"training.json"),"rank":4,"scale":.5,"epochs":6,
        "exact_checkpoint_revision":study.get(ROOT/"outputs/Qwen4-weight-transfer/lineage.json")["revision"],"actual_shard_sha256":field_shards,
        "transfer_archive_sha256":lock["previous_reserve_sha256"],"future_replication_sha256":lock["future_reserve_sha256"],
        "data_sha256":lock["data_sha256"],"training_code_sha256":sha(Path(__file__)),
        "native_capture_sha256":sha(study.EXE),"native_reference_math_sha256":sha(R1/"fit.py")})
    print("Locked two distinct Q8 candidates before transfer exam access.",flush=True)
if __name__=="__main__":main()
