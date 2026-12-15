"""Offline replay of observed expert demand, at the engine's exact pool byte budgets."""
import argparse
import math
from pathlib import Path
import numpy as np
from trace_data import trace,route_rows,digest
from study import HERE,OUT,RUNS,read,write,SLOTS
import experiment as ex

def freeze():
    path=OUT/"expert-cache-protocol.json"
    if path.exists():raise FileExistsError(path)
    write(path,{"frozen_utc":ex.stamp(),"source_sha256":digest(Path(__file__)),"design":"Retrospective engineering replay. The document scores were known. Freeze policies before counting fresh-ledger expert demand. Use the original B-draft or C-draft committed target trace as a demand profile and test the corresponding new-B or new-C trace. Exclude rejected draft rows, prefill and the draft layer. Keep draft expert residency unchanged.",
                "budgets":"Reconstruct the pinned engine's pools in layer order using its three encoded expert matrices, 16-byte alignment, per-slot size equality and 2 GiB maximum full pool. Keep exactly the same occupied slot count per pool as the observed run. Assert exact reproduction of every baseline device label.",
                "policies":"Score the same fresh suffix after 64 eligible positions. Compare the measured static layer-order map, the most frequent experts in the discovery ledger, a profile of the first 64 fresh positions, a causal last-64 profile refreshed every 64 positions, and an optimistic static policy fitted using all scored future positions. Fixed ties use layer and expert ID.",
                "metrics":"Fraction of target expert selections resident, and bytes it would take to replace a baseline map with each proposed map. Trace replay assumes demand stays fixed. Changed physical placement can change routing and outputs. These are simulated hits, not measured speed, energy, or answer quality. Production already has its own adaptive policy."})
def pools():
    names={r["name"]:r for r in read(OUT/"tensor-atlas.json")["rows"]};ps=[];pids=[];sizes=[]
    for il in range(41):
        end=0
        for n in ("ffn_gate_exps","ffn_up_exps","ffn_down_exps"):
            r=names[f"blk.{il}.{n}.weight"];assert r["shape_gguf"][-1]==256 and r["byte_span_including_padding"]%256==0
            end=((end+r["byte_span_including_padding"]//256+15)//16)*16
        pool=next((i for i,(s,n) in enumerate(ps) if s==end and (n+256)*end<=2048*2**20),None)
        if pool is None:pool=len(ps);ps.append([end,0])
        ps[pool][1]+=256;pids.extend([pool]*256);sizes.extend([end]*256)
    return np.array(pids),np.array(sizes),ps
def demand(name):
    tr=trace(RUNS/name);raw=route_rows(RUNS/name);ids=[];flags=[]
    for i,r in sorted(tr["decisions"].items()):
        if r["stage"]!="target":continue
        row=[];gpu=[]
        for il in range(40):
            entries=raw[i,il]
            row.extend(il*256+e for e,_,w in entries);gpu.extend(on for e,on,w in entries)
        ids.append(row);flags.append(gpu)
    return tr,np.array(ids,dtype=np.int32),np.array(flags,dtype=bool)
def profile(ref,base,pid):
    counts=np.bincount(ref.reshape(-1),minlength=40*256);m=np.zeros_like(base)
    for pool in sorted(set(pid.tolist())):
        choices=np.flatnonzero(pid==pool);qty=int(base[choices].sum())
        ordered=np.lexsort((choices,-counts[choices]));m[choices[ordered[:qty]]]=True
    return m
def run_arm(arm):
    hist,seen,_=demand(arm+"-draft");new,actual,flags=demand("new-"+arm)
    ids,sizes,ps=pools()
    base_full=np.zeros(41*256,dtype=bool)
    for il,values in enumerate(new["residents"]):
        for e in values:base_full[il*256+e]=True
    assert hist["residents"]==new["residents"] and int(base_full.sum())==SLOTS[arm]
    previous=read(HERE.parent/"qwen4-backend/runs"/f"39463-{arm}"/"settings.json")["actual"]
    assert int(sizes[base_full].sum())//2**20==previous["expert_cache_mib"]
    base=base_full[:40*256];pid=ids[:40*256];size=sizes[:40*256]
    assert np.array_equal(base[actual],flags)
    held=actual[64:];total=held.size;metrics={}
    def record(key,mask,turnover=None,count=None):
        for pool in set(pid.tolist()):
            assert mask[pid==pool].sum()==base[pid==pool].sum()
        metrics[key]={"resident_uses":int(mask[held].sum()) if count is None else int(count),"expert_uses":int(total),
                      "hit_fraction":float(mask[held].mean()) if count is None else count/total,
                      "hypothetical_loaded_bytes":int(size[mask&~base].sum()) if turnover is None else int(turnover)}
    record("observed_static",base);record("prior_ledger",profile(seen,base,pid));record("first_64",profile(actual[:64],base,pid))
    prior=base;hits=0;loaded=0
    for start in range(64,len(actual),64):
        selected=profile(actual[start-64:start],base,pid);block=actual[start:start+64];hits+=int(selected[block].sum())
        loaded+=int(size[selected&~prior].sum());prior=selected
    record("rolling_64",prior,loaded,hits);record("best_static_with_future",profile(held,base,pid))
    assert all(metrics["best_static_with_future"]["resident_uses"]>=metrics[k]["resident_uses"] for k in ("observed_static","prior_ledger","first_64"))
    return {"slot_count":SLOTS[arm],"trunk_slots":int(base.sum()),"unchanged_draft_slots":int(base_full.sum()-base.sum()),
            "measured_cache_bytes":int(sizes[base_full].sum()),"hardware_pool_count":len(ps),"scored_output_positions":len(held),"policies":metrics}
def main():
    xp=read(OUT/"expert-cache-protocol.json");assert xp["source_sha256"]==digest(Path(__file__))
    rows={a:run_arm(a) for a in ("B","C")};write(OUT/"expert-cache-replay.json",{"design":xp["metrics"],"arms":rows})
    print({a:{k:round(v["hit_fraction"],4) for k,v in r["policies"].items()} for a,r in rows.items()},flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--freeze",action="store_true")
    if p.parse_args().freeze:freeze()
    else:main()
