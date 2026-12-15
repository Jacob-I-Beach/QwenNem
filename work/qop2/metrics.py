"""Ranks are sorted from actual per-token router scores. Compute per-task numbers before macro averages."""
from fixtures import *
from inspect_probe import parse,compare
import numpy as np,math,statistics,sys
def summary(arr):
    a=np.asarray(arr,dtype=np.float64)
    return dict(mean=float(a.mean()),p10=float(np.quantile(a,.1)),median=float(np.median(a)),p90=float(np.quantile(a,.9)))
def stat(z):
    p=z['prob'];r=z['resident'];assert p.shape==r.shape and p.shape[1:]==(40,32)
    m=np.cumsum(p,axis=-1);m8=m[:,:,7]
    res={'positions':len(p),'rows':len(p)*40,'P8':summary(m8),'P8_relative_P9_gap':summary((p[:,:,7]-p[:,:,8])/p[:,:,7]),
        'P9_within_5pct_of_P8_fraction':float((p[:,:,8]>=p[:,:,7]*.95).mean()),
        'P9_within_1pct_of_P8_fraction':float((p[:,:,8]>=p[:,:,7]*.99).mean()),
        'weights':{},'placement':{}}
    for k in (4,6,8,10,12,16,24,32):
        gain=m[:,:,k-1]/m8
        res['weights'][str(k)]={'selected_probability':summary(m[:,:,k-1]),'ratio_to_native':summary(gain),
            'native_coefficient_factor_if_renormalized':summary(1/gain)}
    for i,j in [(0,8),(8,12),(8,16),(16,24),(24,32)]:
        res['placement'][f'{i+1}-{j}']={'static_resident_fraction':float(r[:,:,i:j].mean()),
             'mean_outside_static_map_per_position':float((~r[:,:,i:j]).sum(axis=(1,2)).mean())}
    return res
def shapes(views):
    # Use one copy of each case, then average across cases so the longest does not dominate.
    def part(p):
        mass0=p[:,:,:8].sum(axis=-1)
        return np.stack([p[:,:,6:8].sum(-1)/mass0,p[:,:,8:16].sum(-1)/mass0,(p[:,:,8]>=.95*p[:,:,7]).astype('float64')],axis=-1).mean(0)
    table=np.stack([part(v['prob']) for v in views.values()])
    means=table.mean(0);donors,recips=means[:,0],means[:,1]
    old=read(ROOT/'outputs/Qwen4-routing-research/offline-results.json')['arms']
    templates={}
    for name in ('B','C'):
        ref=old[name]['width_proxies'];prior=np.array(ref['prior_means'])
        lo=ref['prior_donors_k6'];hi=ref['prior_recipients_k16']
        assert len(lo)==16 and len(hi)==4 and set(lo).isdisjoint(hi)
        pop=(float(donors.mean())*16)/40
        actual=float(donors[lo].sum()/40)
        templates[name]={'donor_layers':lo,'recipient_layers':hi,'rank7_8_mean_correlation':float(np.corrcoef(prior,donors)[0,1]),
            'omitted_relative_mass_per_layer':actual,'random_expectation':pop,'omitted_reduction_vs_random':1-actual/pop,
            'additional_relative_mass_chosen':float(recips[hi].mean()),'additional_relative_mass_any_layer':float(recips.mean()),
            'recipient_lift_vs_uniform':float(recips[hi].mean()/recips.mean())-1,
            'donor_direction_count':int((table[:,lo,0].mean(axis=1)<table[:,:,0].mean(axis=1)).sum()),
            'recipient_direction_count':int((table[:,hi,1].mean(axis=1)>table[:,:,1].mean(axis=1)).sum()),
            'per_task_lift':{key:dict(removed_reduction=float(1-t[lo,0].mean()/t[:,0].mean()),recipient_lift=float(t[hi,1].mean()/t[:,1].mean()-1)) for key,t in zip(views.keys(),table)}}
    return dict(layers=[{'layer':i,'relative_mass_removed_by_6':float(m[0]),'extra_mass_for_16_over_8':float(m[1]),'near_boundary_fraction':float(m[2])} for i,m in enumerate(means)],frozen_schedules=templates,
          highest_extra_mass_layers=np.argsort(-recips)[:4].tolist(),lowest_removed_mass_layers=np.argsort(donors)[:16].tolist())
def analyze(root,mtp):
    rows=read(root/f'rows-{mtp}.json');assert len(rows)==len(ORDER)*8
    controls=read(root/f'parity-{mtp}.json')
    views={};observations={};by_case={};ledger=[]
    for var in ('release','mailbox','shadow'):
        folder=root/f'{var}-{mtp}';data=[json.loads(t) for t in (folder/'usage.json').read_text(encoding='utf8').splitlines() if t.strip()]
        entered=[z for z in rows if z['variant']==var]
        assert len(data)==1+len(entered),(folder,len(data),len(entered))
        for row,d in zip(entered,data[1:],strict=True):
            assert (row['prompt_n'],row['generated'],row['cache_n'])==(d['prompt_tokens'],d['completion_tokens'],d['cached_tokens'])
            assert abs(row['decode_s']-d['decode_ms']/1000)<.01
            assert row['input_hash']==digest(compact(payload(row['key'])).encode())
        ledger.append(dict(profile=var,scored=len(entered),excluded_warmups=1,usage_sha256=sha(folder/'usage.json')))
    for key in ORDER:
        group=[r for r in rows if r['key']==key]
        measured=[x for x in group if x['mode'] in ('mailbox','shadow')]
        assert compare(group,False)==controls['controls'][key]['visible']
        assert compare(measured,True)==controls['controls'][key]['internal']
        for r in measured:
            tag=f"{r['mode']}-{key}-{r['rep']}"
            path=root/(r['variant']+'-'+str(mtp))/'observations'/tag
            receipt,z=parse(path,r['generated'])
            assert all(v==r[k]for k,v in receipt.items())
            if r['mode']=='shadow' and r['rep']==1:views[key]=z
        by_case[key]=dict(visible_hashes=len({x['answer_sha256'] for x in group}),prefill_hashes=len({x['prefill_bytes_sha256']for x in measured}),
             decode_hashes=len({x['logit_sequence_sha256'] for x in measured}),top8_hashes=len({x['native_top8_sha256']for x in measured}),
             map_hashes=len({x['placement_sha256']for x in measured}),unchanged=not compare(group,False) and not compare(measured,True),
             original_reply=group[0]['answer'],original_finish=group[0]['finish'],committed_rows=len(views[key]['prob'])*40,top16=stat(views[key]))
    shadow=[x for x in rows if x['mode']=='shadow']
    for mode in ('release','off','mailbox','shadow'):
        g=[x for x in rows if x['mode']==mode];dt=sum(r['decode_s']for r in g)
        observations[mode]={'requests':len(g),'generated':sum(x['generated']for x in g),'decode_s':round(dt,4),
          'wall_s':round(sum(x['wall_s'] for x in g),4),'mean_wall_s':round(statistics.mean(x['wall_s']for x in g),4),
          'median_wall_s':round(statistics.median(x['wall_s']for x in g),4)}
    allrows={k:np.concatenate([v[k]for v in views.values()])for k in ('prob','ids','resident')}
    integrity=dict(eligible_rows_checked_with_repeats=sum(x['row_checks']for x in shadow),
       committed_rows_checked_with_repeats=sum(x['verified_committed_rows']for x in shadow),max_abs_scale_error=max(x['weight_max_error']for x in shadow),
       selection_set_errors=sum(x['set_mismatch'] for x in shadow),order_disagreements=sum(x['order_mismatch'] for x in shadow),
       tied_cutoffs=sum(x['boundary_ties']for x in shadow),observed_batch_widths=sorted({w for x in shadow for w in x['batch_widths']}),
       stable_shadow_captures=sum(bool(v['same_scores']) for v in controls['controls'].values()))
    result=dict(draft=mtp,valid=controls['valid'],ledger=ledger,placement=controls['stages'],controls=controls['controls'],cost=observations,
       integrity=integrity,scope='All paths keep eight routed experts active. Aggregates count one shadow copy per task. Layer summaries give each task one vote. Comparisons of wider routing are counterfactual score masses only. Time includes diagnostics.',
       observed=stat(allrows),case_results=by_case,layer_test=shapes(views))
    save(OUT/f'measurements-mtp{mtp}.json',result)
    save(OUT/f'requests-mtp{mtp}.json',rows)
    return result
if __name__=='__main__':
    root=HERE/'runs'/sys.argv[1]
    for mtp in (0,1):
        if (root/f'parity-{mtp}.json').exists():
            d=analyze(root,mtp)
            print('MTP',mtp,'control',d['valid'],d['integrity'])
            print('k16',d['observed']['weights']['16'],'8/9',d['observed']['P9_within_5pct_of_P8_fraction'])
            for n,r in d['layer_test']['frozen_schedules'].items():print(n,r['omitted_reduction_vs_random'],r['recipient_lift_vs_uniform'],r['recipient_direction_count'])
