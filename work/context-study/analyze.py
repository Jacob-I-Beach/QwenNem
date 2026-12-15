"""Fit the declared recoverability rule and compute query-paired, fixed-policy comparisons."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata

from corpus import RESULT,H,dump
from retrieve import FEATURES


def read(path):
    with path.open(encoding='utf-8') as f: return [json.loads(x) for x in f if x.strip()]


def regression(x,y):
    mu=x.mean(axis=0); sd=x.std(axis=0); sd[sd<1e-8]=1
    z=np.column_stack((np.ones(len(x)),(x-mu)/sd))
    def loss(w):
        s=z@w; v=np.logaddexp(0,s).sum()-y@s+.5*(w[1:]@w[1:]); g=z.T@(expit(s)-y); g[1:]+=w[1:]; return v,g
    fit=minimize(loss,np.zeros(z.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':1000,'ftol':1e-13,'gtol':1e-7})
    if not fit.success: raise RuntimeError(fit.message)
    return {'mean':mu.tolist(),'sd':sd.tolist(),'weights':fit.x.tolist()}


def predict(f,x):
    w=np.array(f['weights']); return expit(w[0]+((x-np.array(f['mean']))/np.array(f['sd']))@w[1:])


def ci_pair(values,base,indices):
    diff=np.asarray(values)-np.asarray(base); boot=diff[indices].mean(axis=1)
    return [float(diff.mean()),*map(float,np.quantile(boot,[.025,.975]))]


def auc(y,s):
    n=int(y.sum()); m=len(y)-n
    return float((rankdata(s)[y.astype(bool)].sum()-n*(n+1)/2)/(m*n)) if n and m else None


def overlaps(rows):
    parent=list(range(len(rows))); first={}
    def root(n):
        while n!=parent[n]: parent[n]=parent[parent[n]]; n=parent[n]
        return n
    for i,r in enumerate(rows):
        for h in r['gold_hashes']:
            if h in first: parent[root(i)]=root(first[h])
            else: first[h]=i
    group=defaultdict(list)
    for i in range(len(rows)): group[root(i)].append(i)
    return list(group.values())


def evaluate(rows,models,train):
    n=len(rows); k=round(n*.25); fraction=k/n; X=np.array([r['features'] for r in rows]);
    vals=lambda key,mode:np.array([r[key][mode] for r in rows],dtype=float)
    A,M,B=[vals('complete',c) for c in ('small','medium','large')]; ca,cm,cb=[vals('tokens',c) for c in ('small','medium','large')]
    gains=B-A; assert set(gains)<={0.,1.}; ties=np.array([H('tie|'+r['id']) for r in rows]);
    scores={'gain':predict(models['gain'],X),'failure':predict(models['failure'],X),'disagreement':X[:,6],'low_margin':-X[:,5],'oracle':gains}
    for key in ('score_only','format_only'):
        scores[key]=predict(models[key],X[:,models[key]['columns']])
    switches={}
    for name,v in scores.items():
        mask=np.zeros(n); mask[np.lexsort((ties,-v))[:k]]=1; switches[name]=mask
    switches['random']=np.full(n,fraction)
    out={c:vals('complete',c) for c in ('bm25','bge','small','medium','large')}; costs={c:vals('tokens',c) for c in out}
    for c,gate in switches.items(): out[c]=A+gate*gains; costs[c]=ca+gate*(cb-ca)
    rng=np.random.default_rng(55402); indices=rng.integers(n,size=(5000,n));
    policies={}
    for c,v in out.items():
        policies[c]={'coverage':float(v.mean()),'tokens':float(costs[c].mean()),'vs_medium':ci_pair(v,M,indices),'vs_random':ci_pair(v,out['random'],indices)}
        if c in scores: policies[c].update({'gain_auc':auc(gains,scores[c]),'gain_rate_on_expanded':float((switches[c]@gains)/k)})
    # A second random comparator matches the gain rule's number of expansions in each equal-size incremental-cost decile.
    cost_sorted=np.argsort(cb-ca,kind='stable'); shares=np.zeros(n)
    for group in np.array_split(cost_sorted,10): shares[group]=switches['gain'][group].mean()
    matched=A+shares*gains
    gold_train={h for r in train for h in r['gold_hashes']}; q_train={r['qid_hash'] for r in train}
    clean=np.array([not set(r['gold_hashes'])&gold_train and r['qid_hash'] not in q_train for r in rows]);
    groups=overlaps(rows); summ=np.array([(out['gain'][g]-M[g]).sum() for g in groups]); sizes=np.array(list(map(len,groups)))
    group_indices=rng.integers(len(groups),size=(5000,len(groups))); cluster_boot=summ[group_indices].sum(axis=1)/sizes[group_indices].sum(axis=1)
    summary={'n':n,'expanded':k,'eligible_gain':int(gains.sum()),'small_complete':int(A.sum()),'large_incomplete':int((1-B).sum()),
             'actual_corpus_tokens_median_p10_p90':np.quantile([r['corpus_tokens_sum'] for r in rows],[.5,.1,.9]).tolist(),
             'rows_with_gold_unit_over_large':sum(max(r['gold_tokens'])>1536 for r in rows),'policies':policies,
             'cost_matched_random':{'coverage':float(matched.mean()),'tokens':float((ca+shares*(cb-ca)).mean()),'gain_minus_matched':ci_pair(out['gain'],matched,indices)},
             'disjoint_from_fit':int(clean.sum()),'heldout_exact_question_overlap':sum(r['qid_hash'] in q_train for r in rows),
             'diff_without_shared_units':float((out['gain'][clean]-M[clean]).mean()) if clean.any() else None,
             'support_components':len(groups),'largest_component':int(max(sizes)),'clustered_ci_vs_medium':np.quantile(cluster_boot,[.025,.975]).tolist(),
             'passes':bool(policies['gain']['vs_medium'][0]>=.03 and policies['gain']['vs_medium'][1]>0 and abs(costs['gain'].mean()/cm.mean()-1)<=.05)}
    if 'time' in rows[0]['complete']:
        temporal={}
        for group in ['all']+sorted({r['family'] for r in rows}):
            mask=np.array([group=='all' or r['family']==group for r in rows]); base=A[mask]; t=vals('complete','time')[mask]; sham=vals('complete','time_sham')[mask]; ix=rng.integers(len(t),size=(5000,len(t)))
            temporal[group]={'n':int(mask.sum()),'normal':float(base.mean()),'time':float(t.mean()),'sham':float(sham.mean()),'time_vs_sham':ci_pair(t,sham,ix)}
        summary['temporal']=temporal
    rows_out=[]
    for i,r in enumerate(rows):
        rows_out.append({'id':r['id'],'family':r['family'],'gain_probability':float(scores['gain'][i]),'failure_probability':float(scores['failure'][i]),
                         'switch':{c:int(v[i]) for c,v in switches.items() if c!='random'},'small':int(A[i]),'medium':int(M[i]),'large':int(B[i]),
                         'complete_gain_route':int(out['gain'][i]),'tokens_used_gain_route':int(costs['gain'][i]),'fit_disjoint_support':bool(clean[i])})
    return summary,rows_out


def run():
    mem=read(RESULT/'mem.jsonl'); train=[r for r in mem if r['split']=='fit']; test=[r for r in mem if r['split']=='test']; transfer=read(RESULT/'music.jsonl')
    assert {r['id'] for r in train}.isdisjoint(r['id'] for r in test)
    x=np.array([r['features'] for r in train]); A=np.array([r['complete']['small'] for r in train]); B=np.array([r['complete']['large'] for r in train]);
    models={'gain':regression(x,B-A),'failure':regression(x,1-A)}; all_results={'fit_n':len(train),'fit_gains':int((B-A).sum()),'features':FEATURES}
    for key,cols in [('score_only',[2,3,4,5,6]),('format_only',[0,1,7,8,9,10,11])]:
        models[key]=regression(x[:,cols],B-A); models[key]['columns']=cols
    dump(RESULT/'policy.json',models)
    for name,rows in [('mem',test),('music',transfer)]:
        summary,predictions=evaluate(rows,models,train); all_results[name]=summary; dump(RESULT/f'{name}-decisions.json',predictions)
        print(name,summary['n'],{c:(round(z['coverage'],4),round(z['tokens'],1)) for c,z in summary['policies'].items()},summary['passes'])
    dump(RESULT/'selection-results.json',all_results)


if __name__=='__main__': run()
