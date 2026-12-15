"""Read anonymous target decisions and compare only identical, actually committed prefixes."""
import hashlib
import json
from pathlib import Path
import struct
import numpy as np

def read(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def digest(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def trace(folder):
    root=Path(folder)/"probe";start=read(root/"start.json")
    committed=read(root/"committed.json")
    tokens=committed["tags"]
    by={}
    for line in (root/"decisions.jsonl").read_text(encoding="utf-8").splitlines():
        rec=json.loads(line);i=rec["i"]
        if 0<=i<len(tokens) and rec["chosen"]==tokens[i]:
            if i in by and by[i]!=rec:raise ValueError(f"Ambiguous committed choice at {i}")
            by[i]=rec
    assert 0 in by and by[0]["stage"]=="prefill" and all(v["winner"]==v["top"][0][0] for v in by.values())
    arrays=read(root/"resident.json")
    assert all(len(set(row))==len(row) for row in arrays)
    return {"root":root,"start":start,"committed":tokens,"close":committed["close_index"],"decisions":by,
            "residents":arrays,"placement_hash":hashlib.sha256(json.dumps(arrays,separators=(",",":")).encode()).hexdigest()}

def fork(a,b):
    ta,tb=a["committed"],b["committed"]
    return next((i for i,(x,y) in enumerate(zip(ta,tb)) if x!=y),None)

def route_rows(folder):
    p=Path(folder)/"probe/routes.bin"
    rows={}
    with p.open("rb") as f:
        while prefix:=f.read(8):
            position,layer,k=struct.unpack("<IHH",prefix); data=f.read(8*k)
            if len(data)!=8*k:raise ValueError("Truncated route trace")
            entries=list(struct.iter_unpack("<HBBf",data))
            assert k==8 and all(res in (0,1) and pad==0 for _,res,pad,_ in entries)
            v=[(expert,bool(res),weight) for expert,res,_,weight in entries]
            assert len({e for e,_,_ in v})==k
            if (position,layer) in rows:raise ValueError("Multiple committed route rows at one position and layer")
            rows[position,layer]=v
    return rows

def rank(rec,label):
    return next((i for i,x in enumerate(rec["top"],1) if x[0]==label),None)
def score(rec,label):
    return next((x[1] for x in rec["top"] if x[0]==label),None)
def odds(rec,a,b):
    x,y=score(rec,a),score(rec,b)
    return None if x is None or y is None else x-y

def compare_routes(a,b,decision):
    if decision is None or decision==0:return {}
    aa=route_rows(a["root"].parent);bb=route_rows(b["root"].parent)
    layers=sorted({il for i,il in aa.keys()&bb.keys() if i==decision})
    assert len(layers)==40
    same_order=same_set=same_all_weights=resident_changes=overlap=0
    first_order=first_set=first_weight=first_placement=None
    max_delta=0.0
    detail=[]
    for layer in layers:
        x,y=aa[decision,layer],bb[decision,layer]
        idx=[e for e,_,_ in x];idy=[e for e,_,_ in y]
        ma={e:(res,w) for e,res,w in x};mb={e:(res,w) for e,res,w in y};shared=ma.keys()&mb.keys()
        diff=max((abs(ma[e][1]-mb[e][1]) for e in shared),default=0)
        moves=sum(ma[e][0]!=mb[e][0] for e in shared)
        if moves and first_placement is None:first_placement=layer
        if diff and first_weight is None:first_weight=layer
        if idx!=idy and first_order is None:first_order=layer
        if set(idx)!=set(idy) and first_set is None:first_set=layer
        eq=set(idx)==set(idy) and diff==0
        same_all_weights+=eq;same_order+=idx==idy;same_set+=set(idx)==set(idy)
        overlap+=len(shared);resident_changes+=moves;max_delta=max(max_delta,diff)
        detail.append({"layer":layer,"same_order":idx==idy,"same_set":set(idx)==set(idy),"shared":len(shared),
                       "shared_changing_device":moves,"max_shared_router_weight_abs_delta":diff})
    return {"layers":len(layers),"same_top8_sets":same_set,"same_top8_orders":same_order,"layers_with_identical_weights_and_sets":same_all_weights,
            "shared_expert_assignments":overlap,"out_of":len(layers)*8,"shared_changing_device":resident_changes,
            "first_layer_different_order":first_order,"first_layer_different_set":first_set,
            "first_layer_different_shared_weight":first_weight,"first_layer_different_placement":first_placement,
            "max_shared_router_weight_abs_delta":max_delta,"by_layer":detail}

def compare(a,b,with_routes=True):
    index=fork(a,b);common=min(len(a["committed"]),len(b["committed"])) if index is None else index
    x=np.fromfile(a["root"]/"prefill.f32",dtype="<f4");y=np.fromfile(b["root"]/"prefill.f32",dtype="<f4")
    assert len(x)==len(y)==a["start"]["vocab"]==b["start"]["vocab"]
    finite=np.isfinite(x)&np.isfinite(y);diff=x[finite].astype(np.float64)-y[finite].astype(np.float64)
    out={"same_completed_sequence":a["committed"]==b["committed"],"common_committed_tokens":common,"first_fork_zero_based":index,
         "same_physical_map":a["residents"]==b["residents"],"prefill":{"byte_identical":x.tobytes()==y.tobytes(),
         "different_f32_positions":int(np.count_nonzero(x.view("<u4")!=y.view("<u4"))),"num_logits":len(x),
         "maximum_finite_abs_delta":float(np.max(np.abs(diff))),"rms_finite_delta":float(np.sqrt(np.mean(diff**2))),
         "same_argmax":int(np.argmax(x))==int(np.argmax(y))}}
    upto=common+(index is not None)
    paired=[(i,a["decisions"][i],b["decisions"][i]) for i in range(upto) if i in a["decisions"] and i in b["decisions"]]
    out["first_distinct_logit_fingerprint"]=next((i for i,u,v in paired if u["logit_fingerprint"]!=v["logit_fingerprint"]),None)
    out["first_different_target_batch_geometry"]=next((i for i,u,v in paired if (u["width"],u["row"])!=(v["width"],v["row"])),None)
    out["paired_decisions_through_fork"]=len(paired)
    if index is not None and index in a["decisions"] and index in b["decisions"]:
        left,right=a["decisions"][index],b["decisions"][index];p,q=left["chosen"],right["chosen"]
        out["fork"]={"one_based_position":index+1,"before_thinking_closed_in_both":all(t["close"] is not None and index<t["close"] for t in (a,b)),
                     "left_stage":left["stage"],"right_stage":right["stage"],"left_batch_width_and_row":[left["width"],left["row"]],
                     "right_batch_width_and_row":[right["width"],right["row"]],"left_top_two_logit_gap":left["top"][0][1]-left["top"][1][1],
                     "right_top_two_logit_gap":right["top"][0][1]-right["top"][1][1],"rank_of_right_choice_on_left":rank(left,q),
                     "rank_of_left_choice_on_right":rank(right,p),"left_minus_right_logit_on_left":odds(left,p,q),
                     "left_minus_right_logit_on_right":odds(right,p,q)}
        if with_routes:out["routing_at_fork"]=compare_routes(a,b,index)
    return out
