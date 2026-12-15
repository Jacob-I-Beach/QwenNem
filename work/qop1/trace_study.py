"""Read-only analysis of four previously collected synthetic Qwen routing traces. No model is loaded."""
from pathlib import Path
from hashlib import sha256
import sys,json
import numpy as np
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
HIST=BASE/'work/qwen4-divergence'
ORIG=BASE/'outputs/Qwen4-divergence-study'
OUT=BASE/'outputs/Qwen4-routing-research'
sys.path.insert(0,str(HIST))
from trace_data import trace,read,digest
NE=40*256
def save(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def traces(name):
    folder=HIST/'runs'/name;t=trace(folder)
    positions=[i for i,r in sorted(t['decisions'].items()) if r['stage']=='target']
    rec=np.dtype([('i','<u4'),('l','<u2'),('k','<u2'),('items',np.dtype([('id','<u2'),('res','u1'),('pad','u1'),('w','<f4')]),(8,))])
    path=folder/'probe/routes.bin'
    assert path.stat().st_size%rec.itemsize==0 and rec.itemsize==72
    raw=np.fromfile(path,dtype=rec)
    assert np.all(raw['k']==8)
    valid=raw[np.isin(raw['i'],positions)&(raw['l']<40)]
    rows=valid[np.lexsort((valid['l'],valid['i']))].reshape(-1,40)
    assert np.array_equal(rows['i'][:,0],positions) and np.all(rows['l']==np.arange(40))
    assert np.all(rows['i']==np.array(positions)[:,None])
    rawids=rows['items']['id'].astype(np.int32)
    ids=rawids+np.arange(40)[None,:,None]*256
    w=rows['items']['w'].astype(np.float64)
    assert np.all(rawids<256) and np.all(np.diff(np.sort(rawids,axis=-1),axis=-1)>0)
    assert np.isfinite(w).all() and np.all(w>=0) and np.max(np.abs(w.sum(-1)-1))<1e-4
    w=np.sort(w/w.sum(-1,keepdims=True),axis=-1)[:,:,::-1]
    mapping=np.zeros(41*256,bool)
    for k,slots in enumerate(t['residents']):
        for slot in slots:mapping[k*256+slot]=True
    assert np.array_equal(mapping[ids],rows['items']['res'].astype(bool))
    return ids,w,mapping,{f:digest(folder/'probe'/f) for f in ('committed.json','decisions.jsonl','resident.json','routes.bin')}
def pools():
    data={r['name']:r for r in read(ORIG/'tensor-atlas.json')['rows']}
    batches=[];ix=[];sizes=[];params=[]
    for layer in range(41):
        payload=elements=0
        for n in ('gate','up','down'):
            q=data[f'blk.{layer}.ffn_{n}_exps.weight']
            assert q['shape_gguf'][-1]==256 and q['byte_span_including_padding']%256==0
            payload=(payload+q['byte_span_including_padding']//256+15)//16*16
            elements+=q['elements']//256
        j=next((j for j,(size,items) in enumerate(batches) if size==payload and (items+256)*size<=2048*1024**2),None)
        if j is None:j=len(batches);batches.append([payload,0])
        batches[j][1]+=256;ix.extend([j]*256);sizes.extend([payload]*256);params.append(elements)
    return np.array(ix),np.array(sizes),np.array(params[:40])
def profile(ids,initial,pid):
    return select(np.bincount(ids.ravel(),minlength=NE),initial,pid,False)
def select(score,previous,pid,cap):
    result=previous.copy()
    for j in np.unique(pid):
        ids=np.flatnonzero(pid==j);quantity=previous[ids].sum()
        if not quantity:continue
        if not cap:
            order=np.lexsort((ids,-score[ids]))
            result[ids]=False;result[ids[order[:quantity]]]=True
        else:
            cold=ids[previous[ids]];hot=ids[~previous[ids]]
            cold=cold[np.lexsort((-cold,score[cold]))];hot=hot[np.lexsort((hot,-score[hot]))]
            for a,b in zip(cold[:2],hot[:2]):
                if score[b]-score[a]>=2:result[b]=True;result[a]=False
        assert result[ids].sum()==quantity
    return result
def replay(seen,live,base,pid,sizes,policy):
    start=base.copy()
    prior=np.bincount(seen.ravel(),minlength=NE)/len(seen)
    anchor=profile(seen,base,pid)
    previous=anchor.copy() if policy not in ('static','rolling') else start.copy()
    init=int(sizes[previous&~base].sum())
    swapped=filled=0;hits=0;blocks=[]
    for i in range(64,len(live),64):
        current=live[i:i+64]
        if policy in ('static','prior'):new=previous
        else:
            score=np.bincount(live[i-64:i].ravel(),minlength=NE).astype(float)
            if 'blend' in policy:score+=128*prior
            new=select(score,previous,pid,policy.endswith('_bounded'))
        moved=int(sizes[new&~previous].sum())
        used=int(new[current].sum())
        swapped+=int((new&~previous).sum());filled+=moved;hits+=used
        blocks.append([i,len(current),used,moved]);previous=new
    return dict(hits=hits,uses=int(live[64:].size),fraction=hits/live[64:].size,initial_bytes=init,later_bytes=filled,total_bytes=init+filled,post_init_swaps=swapped,blocks=blocks)
def arm(arm,ref,ix,sizes):
    seen,w0,b0,d0=traces(arm+'-draft');live,w1,b1,d1=traces('new-'+arm)
    assert np.array_equal(b0,b1) and int(sizes[b1].sum())==ref['measured_cache_bytes']
    assert len(live)-64==ref['scored_output_positions']
    pid=ix[:NE];unit=sizes[:NE];base=b1[:NE]
    results={p:replay(seen,live,base,pid,unit,p)for p in ('static','prior','rolling','rolling_bounded','blend','blend_bounded')}
    for p,old in [('static','observed_static'),('prior','prior_ledger'),('rolling','rolling_64')]:
        m=ref['policies'][old]
        assert (results[p]['hits'],results[p]['uses'],results[p]['total_bytes'])==(m['resident_uses'],m['expert_uses'],m['hypothetical_loaded_bytes'])
    # Both bounded policies warm from the same prior. Include an unbounded rolling variant with the same warm start.
    results['rolling_warm']=replay(seen,live,base,pid,unit,'rolling_warm')
    old=w0[:,:,6:].sum(-1).mean(0)
    order=np.lexsort((np.arange(40),old))
    donors=order[:16];recipients=order[-4:]
    w=w1[64:];tails=w[:,:,6:].sum(-1);held=tails.mean(0)
    plan=np.full(40,8);plan[donors]=6;plan[recipients]=16
    assert plan.sum()==320
    payload_by_layer=unit[::256]
    assert (plan@payload_by_layer)==8*payload_by_layer.sum()
    stats={'prior_donors_k6':sorted(donors.tolist()),'prior_recipients_k16':sorted(recipients.tolist()),
        'unchanged_k8':np.flatnonzero(plan==8).tolist(),'prior_means':old.tolist(),'new_means':held.tolist(),
        'rank7_8_all_layers_mean':float(held.mean()),'rank7_8_chosen_mean':float(held[donors].mean()),
        'rank7_8_for_widening_group':float(held[recipients].mean()),
        'relative_reduction_of_omitted_weight_vs_random':1-float(held[donors].mean()/held.mean()),
        'fraction_of_total_trunk_mass_removed':float(held[donors].sum()/40),
        'uniform_donor_expectation':float(held.mean()*16/40),
        'correlation_of_layer_means':float(np.corrcoef(old,held)[0,1]),
        'known_6_of_8_mass_quantiles':np.quantile(1-tails,[0.1,0.5,0.9]).tolist(),
        'mean_upper_bound_extra_mass_relative_to_top8_for_k16':float(8*w[:,:,-1].mean()),
        'assignment_count':int(plan.sum()),'selected_encoded_bytes':int(plan@payload_by_layer)}
    return {'prior_sha256':d0,'evaluation_sha256':d1,'prior_output_positions':len(seen),'scored_output_positions':len(live)-64,
        'cache_bytes_including_unchanged_draft':int(sizes[b1].sum()),'width_proxies':stats,'placement':results}
def main():
    design=read(HERE/'design.json');ref=read(ORIG/'expert-cache-replay.json')['arms']
    ix,sizes,params=pools();assert params.sum()==125829120 and sizes[:NE:256].sum()==65*1024**2
    states={k:arm(k,ref[k],ix,sizes)for k in ('B','C')}
    rows=[dict(k=k,expert_calls=k*40,params_extra_vs_base=int((k-8)*params.sum()),selected_MiB=k*65)for k in (4,6,8,10,12,16,24,32)]
    output=dict(design=design,code_sha256=digest(Path(__file__)),trace_loader_sha256=digest(HIST/'trace_data.py'),atlas_sha256=digest(ORIG/'tensor-atlas.json'),baseline_sha256=digest(ORIG/'expert-cache-replay.json'),block_fields=['start_position','positions','resident_selections','replacement_bytes'],widths=rows,arms=states)
    save(OUT/'offline-results.json',output)
    for key,r in states.items():
        print(key,r['scored_output_positions'])
        print({k:v for k,v in r['width_proxies'].items()if k not in ('prior_means','new_means')})
        for k,v in r['placement'].items():print(k,v['hits'],round(v['fraction']*100,4),round(v['total_bytes']/2**30,4),v['post_init_swaps'])
if __name__=='__main__':main()
