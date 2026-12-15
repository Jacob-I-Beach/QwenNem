"""Summaries for reader audits, follow-up allocation, cache-state and architecture interventions."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import numpy as np

from corpus import RESULT,H,dump
from analyze import ci_pair,read,overlaps
from reader import norm,year_cases


def reader_results(suffix):
    qa=read(RESULT/f'reader-qa{suffix}.jsonl'); yrs=read(RESULT/f'reader-years{suffix}.jsonl')
    ids=sorted({r['id'] for r in qa}); yids=sorted({r['id'] for r in yrs}); assert len(qa)==96*6 and len(yrs)==48*4
    grouped={(r['id'],r['condition']):r for r in qa}; ygroup={(r['id'],r['condition']):r for r in yrs}
    points=lambda mode,k:np.array([grouped[i,mode][k] for i in ids]); years=lambda mode,k:np.array([ygroup[i,mode][k] for i in yids]);
    rng=np.random.default_rng(55402); ix=rng.integers(96,size=(5000,96)); iy=rng.integers(48,size=(5000,48));
    qsum={name:{k:float(points(name,k).mean()) for k in ('em','f1')} for name in ('closed','small','medium','large','full','gold')}
    for name in qsum:
        qsum[name]['explicit_unknown_rate']=sum(norm(grouped[i,name]['prediction'])=='unknown' for i in ids)/len(ids)
    ys={name:{k:float(years(name,k).mean()) for k in ('correct','said_old','said_new')} for name in ('closed','original','placebo','target')}
    M=points('small','em'); B=points('large','em'); base=years('original','correct'); target=years('target','correct')
    import re
    from corpus import music_rows
    originals={r['id']:r for r in music_rows()}; yr_refs=[]
    for i in yids:
        r=originals[i]; yr=r['answer']; refs=[H(yr+'|'+p['paragraph_text'].strip()) for p in r['paragraphs'] if p['is_supporting'] and re.search(r'\b'+yr+r'\b',p['title']+'\n'+p['paragraph_text'])]; yr_refs.append({'gold_hashes':refs})
    comps=overlaps(yr_refs); joint=base*target
    return {'qa':qsum,'q_n':96,'years':ys,'year_n':48,'year_joint_n':int(joint.sum()),'year_components':len(comps),'largest_year_component':max(map(len,comps)),
        'year_macro_component_joint':float(np.mean([joint[g].mean() for g in comps])),
        'year_target_vs_placebo':ci_pair(target,years('placebo','correct'),iy),'year_placebo_vs_original':ci_pair(years('placebo','correct'),base,iy),
        'year_target_correct_given_original':float((base*target).sum()/max(1,base.sum())),
        'small_to_large_em_helped':int((B>M).sum()),'small_to_large_em_harmed':int((B<M).sum()),'large_vs_small_f1':ci_pair(points('large','f1'),points('small','f1'),ix),
        'gold_vs_full_f1':ci_pair(points('gold','f1'),points('full','f1'),ix),'generation_limit_rate':sum(r['stop']=='length' for r in qa)/len(qa)}


def ridge(x,y):
    mu=x.mean(axis=0); sd=x.std(axis=0); sd[sd<1e-8]=1; z=(x-mu)/sd
    w=np.linalg.solve(z.T@z+10*np.eye(z.shape[1]),z.T@(y-y.mean()))
    return lambda a:(a-mu)@ (w/sd)+y.mean()


def signed_audit():
    base=read(RESULT/'music.jsonl')[:96]; test=read(RESULT/'audit.jsonl')
    assert len(base)==96 and len(test)==240 and {r['id'] for r in base}.isdisjoint(r['id'] for r in test)
    train_reader={(r['id'],r['condition']):r for r in read(RESULT/'reader-qa.jsonl')}; x=np.array([r['features'] for r in base]); X=np.array([r['features'] for r in test]);
    gain=np.array([train_reader[r['id'],'large']['f1']-train_reader[r['id'],'small']['f1'] for r in base]); evidence=np.array([r['complete']['large']-r['complete']['small'] for r in base]);
    scores={'signed':ridge(x,gain)(X),'evidence':ridge(x,evidence)(X)}; ties=np.array([H('tie|'+r['id']) for r in test]); k=60; rng=np.random.default_rng(55402); ix=rng.integers(240,size=(5000,240));
    gtrain={h for r in base for h in r['gold_hashes']}; kept=np.array([not (gtrain&set(r['gold_hashes'])) for r in test]); components=overlaps(test)
    results={'fit_n':96,'test_n':240,'test_disjoint_reference_texts':int(kept.sum()),'components':len(components),'largest_component':max(map(len,components))}; all_dec=[]
    for scale,suffix in [('1.5B',''),('7B','-7b')]:
        raw=read(RESULT/f'reader-audit{suffix}.jsonl'); assert len(raw)==720; R={(r['id'],r['condition']):r for r in raw}
        vals=lambda mode,metric: np.array([R[r['id'],mode][metric] for r in test]); A,M,B=[vals(v,'f1') for v in ('small','medium','large')]; d=B-A
        ca,cm,cb=[np.array([r['tokens'][m] for r in test]) for m in ('small','medium','large')]
        cond={'small':A,'medium':M,'large':B,'random':A+.25*d}; costs={'small':ca,'medium':cm,'large':cb,'random':ca+.25*(cb-ca)}
        for key,s in {**scores,'oracle':d}.items():
            gate=np.zeros(240); gate[np.lexsort((ties,-s))[:k]]=1; cond[key]=A+gate*d; costs[key]=ca+gate*(cb-ca)
            if scale=='1.5B' and key!='oracle': all_dec.extend({'id':r['id'],'rule':key,'expand':int(v),'score':float(sc)} for r,v,sc in zip(test,gate,s))
        summary={key:{'f1':float(v.mean()),'tokens':float(costs[key].mean()),'vs_medium':ci_pair(v,M,ix),'vs_random':ci_pair(v,cond['random'],ix)} for key,v in cond.items()}
        improvement=summary['signed']['vs_medium']; cost=summary['signed']['tokens']/summary['medium']['tokens']-1
        dif=cond['signed']-M; sums=np.array([dif[g].sum() for g in components]); sizes=np.array([len(g) for g in components]); grp=rng.integers(len(sums),size=(5000,len(sums)))
        results[scale]={'arms':summary,'helped_f1':int((d>0).sum()),'harmed_f1':int((d<0).sum()),'equal_f1':int((d==0).sum()),
                        'signed_vs_evidence':ci_pair(cond['signed'],cond['evidence'],ix),'cluster_ci':np.quantile(sums[grp].sum(axis=1)/sizes[grp].sum(axis=1),[.025,.975]).tolist(),
                        'disjoint_delta':float(dif[kept].mean()),'passes':bool(improvement[0]>=.03 and improvement[1]>0 and abs(cost)<=.05)}
    dump(RESULT/'audit-decisions.json',all_dec); return results


def locality(folder,comp,control):
    raw=[json.loads(p.read_text()) for p in sorted((RESULT/folder).glob('*.json'))]; by=defaultdict(dict)
    for r in raw: by[r['arm']][r['seed']]=r
    seeds=sorted(by[control]); assert len(seeds)==5 and all(sorted(v)==seeds for v in by.values());
    for s in seeds:
        assert len({v[s]['corpus_sha256'] for v in by.values()})==1 and len({v[s]['shared_init_sha256'] for v in by.values()})==1
    result={}
    for k,rows in by.items():
        scores=[rows[s]['worst_novel'] for s in seeds]; result[k]={'seeds':seeds,'scores':scores,'mean':float(np.mean(scores)), 'median':float(np.median(scores)),
             'known_layout_wrong_sign_mean':float(np.mean([m['conflict_acc'] for r in rows.values() for i,m in r['metrics'].items() if i[:2] in ('11','22')])),
             'novel_correct_sign_mean':float(np.mean([m['agree_acc'] for r in rows.values() for i,m in r['metrics'].items() if i[:2] in ('12','21')]))}
    dif=np.array(result[comp]['scores'])-result[control]['scores']; return {'arms':result,'median_delta':float(np.median(dif)),'seeds_positive':int((dif>0).sum()),'passes':bool(np.median(dif)>=.1 and (dif>0).sum()>=4)}


def cache_summary():
    rows=read(RESULT/'reader-cache.jsonl'); assert len(rows)==72
    modes=('full_fresh','full_warm','small_fresh'); result={}
    pairs={(r['id'],r['rep'],r['condition']):r for r in rows}
    t=lambda r:r['timings']; median=lambda v:float(np.median(v));
    for m in modes:
        group=[r for r in rows if r['condition']==m]; result[m]={'n':len(group),'median_prompt_ms':median([t(r)['prompt_ms'] for r in group]),'median_wall_ms':median([1000*r['wall_seconds'] for r in group]),
              'prompt_ms_iqr':np.quantile([t(r)['prompt_ms'] for r in group],[.25,.75]).tolist(),
              'median_cached_tokens':median([t(r).get('cache_n',0) for r in group]),'median_evaluated_tokens':median([t(r)['prompt_n'] for r in group]),
              'median_total_prompt_tokens':median([r['usage']['prompt_tokens'] for r in group]),'med_em':float(np.mean([r['em'] for r in group]))}
    warm=[r for r in rows if r['condition']=='full_warm']; qualifying=[r for r in warm if t(r)['cache_n']>=.8*r['usage']['prompt_tokens'] and t(pairs[r['id'],r['rep'],'full_fresh'])['cache_n']==0]
    ratios=[t(pairs[r['id'],r['rep'],'full_fresh'])['prompt_ms']/t(r)['prompt_ms'] for r in qualifying]
    prime=[t(r['prime'])['prompt_ms'] for r in warm]
    break_even=[]
    for r in qualifying:
        saving=t(pairs[r['id'],r['rep'],'small_fresh'])['prompt_ms']-t(r)['prompt_ms']
        if saving>0: break_even.append(int(np.floor(t(r['prime'])['prompt_ms']/saving))+1)
    return {'conditions':result,'qualified_warm':len(qualifying),'median_paired_prefill_speedup':median(ratios) if ratios else None,
       'prefill_only_break_even_median':median(break_even) if break_even else None,'finite_break_even_runs':len(break_even),
       'median_prime_prompt_ms':median(prime),'warm_prefill_beats_small_fresh':sum(t(r)['prompt_ms']<t(pairs[r['id'],r['rep'],'small_fresh'])['prompt_ms'] for r in qualifying),
       'same_prediction_full_fresh_warm':sum(r['prediction']==pairs[r['id'],r['rep'],'full_fresh']['prediction'] for r in qualifying),
       'warm_total_wall_beats_small':sum(r['wall_seconds']<pairs[r['id'],r['rep'],'small_fresh']['wall_seconds'] for r in qualifying)}


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('tasks',nargs='+',choices=['readers','signed','locality','successor','cache']); a=p.parse_args()
    for k in a.tasks:
        result={'readers':lambda:{'1.5B':reader_results(''),'7B':reader_results('-7b')},'signed':signed_audit,'locality':lambda:locality('locality','learned','equal'),
                'successor':lambda:locality('locality-successor','content','position'),'cache':cache_summary}[k]()
        dump(RESULT/(k+'-summary.json'),result); print(k,'verified')
