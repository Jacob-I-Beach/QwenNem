"""Post-hoc length and role controls after observing which candidate displaced an annotated turn."""
import json
import numpy as np
from scipy.stats import rankdata
from analyze import read,ci_pair
from corpus import CACHE,RESULT,H,longmem,tokenizer,dump
from retrieve import lex,pack,QUERY_PREFIX


def main():
    cases,_=longmem(); by_id={c.id:c for c in cases if c.split=='test'}
    old={r['id']:r for r in read(RESULT/'mem-packing.jsonl')}; enc=tokenizer(); vectors=np.load(CACHE/'mem-vectors.npy',mmap_mode='r'); index=json.loads((CACHE/'mem-index.json').read_text()); rows=[]
    for uid,c in by_id.items():
        prior=old[uid]; docs=[u.display for u in c.docs]; sizes=[len(enc.encode_ordinary(t)) for t in docs]
        L=lex(c.question,docs); D=np.einsum('ij,j->i',vectors[[index[H(u.semantic)] for u in c.docs]],vectors[index[H(QUERY_PREFIX+c.question)]])
        order=np.lexsort((np.array([H(t)[:16] for t in docs]),-(1/(60+rankdata(-L,method='average'))+1/(60+rankdata(-D,method='average')))))
        assert pack(order,sizes,768)==prior['packets']['medium']; gold=set(prior['gold']); a=[k for k in order if sizes[k]<=512]; b=[k for k in order if sizes[k]<=512 or '] assistant: ' not in docs[k][:100]]
        row={'id':uid,'family':c.group,'nested':prior['complete']['nested_medium'],'ordinary':prior['complete']['medium']}
        for key,ranking in [('length_limit',a),('assistant_length_limit',b)]:
            picked=pack(ranking,sizes,768); row[key]=int(gold<=set(picked)); row[key+'_units']=picked; row[key+'_tokens']=len(enc.encode_ordinary(''.join(docs[k] for k in picked)))
        rows.append(row)
    rng=np.random.default_rng(55402); summary={}
    for fam in ('all','single-session-assistant','knowledge-update'):
        group=rows if fam=='all' else [r for r in rows if r['family']==fam]; n=len(group); ix=rng.integers(n,size=(5000,n)); get=lambda k:np.array([r[k] for r in group]);
        summary[fam]={'n':n,**{k:float(get(k).mean()) for k in ('ordinary','nested','length_limit','assistant_length_limit','length_limit_tokens','assistant_length_limit_tokens')},'nested_minus_length':ci_pair(get('nested'),get('length_limit'),ix)}
    dump(RESULT/'length-cases.json',rows); dump(RESULT/'length-summary.json',summary); print(summary)


if __name__=='__main__': main()
