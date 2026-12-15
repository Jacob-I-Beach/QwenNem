"""Rank full per-question corpora; pack complete source units under exact text-token ceilings."""
import argparse
from collections import Counter
import hashlib
import json
import math
import re
import time

import numpy as np
from scipy.stats import rankdata

from corpus import CACHE, RESULT, H, dataset, dump, tokenizer

QUERY_PREFIX='Represent this sentence for searching relevant passages: '
WORDS=re.compile(r"[a-z0-9]+")
FEATURES=['log_query_words','log_candidates','bm25_top','bm25_relative_gap','bge_top','bge_gap',
          'top4_disagreement','small_unit_count','small_fraction_filled','log_top8_mean_length',
          'multi_wording','time_wording']


def lex(question,docs):
    terms=sorted(set(WORDS.findall(question.lower())))
    dl=[]; counts=[]
    for text in docs:
        tokens=WORDS.findall(text.lower()); dl.append(len(tokens)); freq=Counter(tokens)
        counts.append([freq[w] for w in terms])
    tf=np.asarray(counts,dtype=float); dl=np.asarray(dl,dtype=float)
    df=(tf>0).sum(axis=0); idf=np.log1p((len(docs)-df+.5)/(df+.5))
    den=1.2*(.25+.75*dl/max(1.,dl.mean()))
    return ((tf*2.2/(tf+den[:,None]+1e-10))*idf).sum(axis=1)


def pack(order,sizes,cap,initial=()):
    selected=list(initial); used=sum(sizes[k] for k in selected); seen=set(initial)
    for k in order:
        k=int(k)
        if k not in seen and used+sizes[k]<=cap:
            selected.append(k); used+=sizes[k]; seen.add(k)
    return selected


def prioritize_time(fused,dates):
    near=list(map(int,fused[:12])); low=min(near,key=lambda k:dates[k]); high=max(near,key=lambda k:dates[k]);
    return list(dict.fromkeys([near[0],low,high]+list(map(int,fused))))


def process(name,packing_check=False):
    cases,excluded=dataset(name); enc=tokenizer(); count=lambda x:len(enc.encode_ordinary(x))
    vec=np.load(CACHE/f'{name}-vectors.npy',mmap_mode='r'); index=json.loads((CACHE/f'{name}-index.json').read_text())
    RESULT.mkdir(exist_ok=True); stem=name+('-packing' if packing_check else ''); output=RESULT/f'{stem}.jsonl'; temp=output.with_suffix('.partial'); started=time.perf_counter()
    sizes_cache={}; records=[]
    with temp.open('w',encoding='utf-8') as f:
        for c in cases:
            docs=[d.display for d in c.docs]; gold={j for j,d in enumerate(c.docs) if d.gold}; hashes=[H(d.semantic) for d in c.docs]
            sizes=[]
            for t in docs:
                h=H(t)
                if h not in sizes_cache: sizes_cache[h]=count(t)
                sizes.append(sizes_cache[h])
            lexical=lex(c.question,docs)
            dense=np.einsum('ij,j->i',vec[[index[h] for h in hashes]],vec[index[H(QUERY_PREFIX+c.question)]])
            ties=np.array([H(t)[:16] for t in docs]); lrank=np.lexsort((ties,-lexical)); drank=np.lexsort((ties,-dense))
            rrf=1/(60+rankdata(-lexical,method='average'))+1/(60+rankdata(-dense,method='average'))
            fused=np.lexsort((ties,-rrf))
            p={'small':pack(fused,sizes,512),'medium':pack(fused,sizes,768),'bm25':pack(lrank,sizes,512),'bge':pack(drank,sizes,512)}
            p['large']=pack(fused,sizes,1536,p['small'])
            if packing_check:
                p['nested_medium']=pack(fused,sizes,768,p['small']); p['independent_large']=pack(fused,sizes,1536)
                p['ladder_large']=pack(fused,sizes,1536,p['nested_medium'])
            if name=='mem':
                dates=np.array([d.date for d in c.docs]); rng=np.random.default_rng(int(H('sham|'+c.id)[:16],16))
                p['time']=pack(prioritize_time(fused,dates),sizes,512); p['time_sham']=pack(prioritize_time(fused,rng.permutation(dates)),sizes,512)
            totals={k:count(''.join(docs[i] for i in v)) for k,v in p.items()}
            assert all(totals[k]<=({'medium':768,'nested_medium':768,'large':1536,'independent_large':1536,'ladder_large':1536}.get(k,512)) for k in p)
            assert set(p['small'])<=set(p['large'])
            L=lexical[lrank]; D=dense[drank]; top=set(lrank[:4]); oth=set(drank[:4]); disagreement=1-len(top&oth)/len(top|oth)
            words=WORDS.findall(c.question.lower()); times=bool(re.search(r'\b(when|before|after|first|last|latest|original|recent|month|year|time|days)\b',c.question,re.I));
            multi=bool(re.search(r'\b(how many|total|both|compare|difference|all|between|which of)\b',c.question,re.I))
            features=[math.log1p(len(words)),math.log1p(len(docs)),float(L[0]),float((L[0]-L[1])/(1+L[0])),float(D[0]),float(D[0]-D[1]),disagreement,len(p['small']),totals['small']/512,math.log1p(np.mean([sizes[i] for i in fused[:8]])),int(multi),int(times)]
            row={'id':c.id,'qid_hash':H(' '.join(c.question.casefold().split())),'family':c.group,'split':c.split,'n_docs':len(docs),
                 'corpus_tokens_sum':sum(sizes),'gold':sorted(gold),'gold_hashes':[hashes[z] for z in sorted(gold)],
                 'gold_tokens':[sizes[z] for z in sorted(gold)],'features':features,'packets':p,'tokens':totals,
                 'complete':{k:int(gold<=set(v)) for k,v in p.items()},'recall':{k:len(gold&set(v))/len(gold) for k,v in p.items()}}
            f.write(json.dumps(row,separators=(',',':'))+'\n'); records.append(row['id'])
            if len(records)%100==0: print(name,'ranked',len(records),flush=True)
    temp.replace(output)
    dump(RESULT/f'{stem}-metadata.json',{'source':name,'n':len(records),'excluded':excluded,'features':FEATURES,
         'ranking_seconds':time.perf_counter()-started,'ids_sha256':H('\n'.join(records))})


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('dataset',choices=['mem','music','audit']); p.add_argument('--packing-check',action='store_true'); a=p.parse_args(); process(a.dataset,a.packing_check)
