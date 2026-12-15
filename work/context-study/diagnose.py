"""Audit source eviction, cache accounting and the counterfactual objective controls."""
import argparse
from collections import Counter
import json
import numpy as np
from corpus import RESULT,dataset,tokenizer,dump
from analyze import read,ci_pair
from secondary import locality


def eviction():
    enc=tokenizer(); out={}
    for name in ('mem','music','audit'):
        cases,_=dataset(name); cases={c.id:c for c in cases}; data=[r for r in read(RESULT/f'{name}-packing.jsonl') if r['split']!='fit']
        added_sizes=[]; majority=Counter(); loss_ids=[]
        for r in data:
            if r['complete']['small'] and not r['complete']['medium']:
                a=set(r['packets']['small']); b=r['packets']['medium']; unit=cases[r['id']].docs[next(i for i in b if i not in a)];
                size=len(enc.encode_ordinary(unit.display)); added_sizes.append(size); loss_ids.append(r['id']);
                majority['assistant' if '] assistant: ' in unit.display[:100] else 'user' if '] user: ' in unit.display[:100] else 'paragraph']+=1
        out[name]={'n':len(data),'lost_case_ids':loss_ids,'length_first_new_p10_median_p90':np.quantile(added_sizes,[.1,.5,.9]).tolist() if added_sizes else [],
                   'first_new_over_512':sum(s>512 for s in added_sizes),'first_new_role':dict(majority)}
    dump(RESULT/'eviction-audit.json',out)


def growth():
    raw=read(RESULT/'growth-cache.jsonl'); assert len(raw)==192
    lookup={(r['id'],r['condition']):r for r in raw}; ids=sorted({r['id'] for r in raw}); assert len(ids)==48
    timings=lambda m,k:np.array([lookup[i,m]['timings'][k] for i in ids]); ix=np.random.default_rng(55402).integers(48,size=(5000,48))
    out={}
    for m in ('medium_fresh','nested_fresh','medium_warm','nested_warm'):
        out[m]={'prompt_ms':float(np.median(timings(m,'prompt_ms'))),'prompt_ms_iqr':np.quantile(timings(m,'prompt_ms'),[.25,.75]).tolist(),
                'cached':float(np.median(timings(m,'cache_n'))),'computed':float(np.median(timings(m,'prompt_n'))),
                'wall_ms':float(np.median([lookup[i,m]['wall_seconds']*1000 for i in ids])),
                'total_input':float(np.mean([lookup[i,m]['usage']['prompt_tokens'] for i in ids]))}
    out['same_notes']=sum(lookup[i,'nested_warm']['same_medium_text'] for i in ids)
    assert max(timings('medium_fresh','cache_n'))==0 and max(timings('nested_fresh','cache_n'))==0
    delta=timings('nested_warm','prompt_ms')-timings('medium_warm','prompt_ms'); mask=np.array([not lookup[i,'nested_warm']['same_medium_text'] for i in ids]);
    out['paired_mean_ms_warm']=ci_pair(timings('nested_warm','prompt_ms'),timings('medium_warm','prompt_ms'),ix)
    out['paired_mean_ms_fresh']=ci_pair(timings('nested_fresh','prompt_ms'),timings('medium_fresh','prompt_ms'),ix)
    out['paired_median_ms_warm']=float(np.median(delta)); out['different_notes_median_ms']=float(np.median(delta[mask])); out['nested_faster_warm']=int((delta<0).sum()); out['n']=48
    out['selected_support']={m:sum(lookup[i,m]['complete_sources'] for i in ids) for m in ('medium_warm','nested_warm')}
    dump(RESULT/'growth-summary.json',out)


def contrasts():
    a=locality('contrast','paired','rowwise'); b=locality('contrast','paired','sham')
    raw=[json.loads(q.read_text()) for q in (RESULT/'contrast').glob('*.json')];
    for s in {r['seed'] for r in raw}:
        z={r['arm']:r['ordered_sha256'] for r in raw if r['seed']==s}; assert z['plain']==z['rowwise']==z['paired'] and z['paired']!=z['sham']
    dump(RESULT/'contrast-summary.json',{'arms':a['arms'],'vs_rowwise':[a['median_delta'],a['seeds_positive']],'vs_sham':[b['median_delta'],b['seeds_positive']], 'passes':a['passes'] and b['passes']})


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('tasks',nargs='+',choices=('eviction','growth','contrast')); a=p.parse_args()
    for task in a.tasks: {'eviction':eviction,'growth':growth,'contrast':contrasts}[task](); print(task,'verified')
