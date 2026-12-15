"""Sensitivity to the physical packing rule at the same model-token ceiling."""
import argparse
import json
import numpy as np
from analyze import read,predict,ci_pair
from corpus import RESULT,H,dump


def coverage():
    models=json.loads((RESULT/'policy.json').read_text()); out={}
    for name in ('mem','music','audit'):
        original={r['id']:r for r in read(RESULT/f'{name}.jsonl')}; rows=[r for r in read(RESULT/f'{name}-packing.jsonl') if r['split']!='fit']
        for r in rows:
            assert all(r['packets'][k]==v for k,v in original[r['id']]['packets'].items())
            assert set(r['packets']['small'])<=set(r['packets']['nested_medium'])<=set(r['packets']['ladder_large'])
        n=len(rows); ix=np.random.default_rng(55402).integers(n,size=(5000,n)); scores=predict(models['gain'],np.array([r['features'] for r in rows])); ties=np.array([H('tie|'+r['id']) for r in rows]); gate=np.zeros(n); gate[np.lexsort((ties,-scores))[:round(n*.25)]]=1
        get=lambda key,budget:np.array([r[key][budget] for r in rows]); small=get('complete','small'); med=get('complete','medium'); nested=get('complete','nested_medium'); large=get('complete','large'); learned=small+gate*(large-small)
        out[name]={'n':n,'small':float(small.mean()),'medium':float(med.mean()),'nested_medium':float(nested.mean()),'large':float(large.mean()),
                   'independent_large':float(get('complete','independent_large').mean()),'ladder_large':float(get('complete','ladder_large').mean()),
                   'medium_tokens':float(get('tokens','medium').mean()),'nested_tokens':float(get('tokens','nested_medium').mean()),
                   'nested_minus_independent':ci_pair(nested,med,ix),'gain_minus_nested':ci_pair(learned,nested,ix),
                   'small_to_medium_rescued':int((med>small).sum()),'small_to_medium_lost':int((med<small).sum()),'small_to_nested_rescued':int((nested>small).sum())}
    dump(RESULT/'packing-summary.json',out); return out


def readers():
    out={}
    for scale,suff in [('1.5B',''),('7B','-7b')]:
        all_nested=read(RESULT/f'reader-nested{suff}.jsonl'); assert len(all_nested)==336
        out[scale]={}
        for label,stem in [('music','qa'),('audit','audit')]:
            original={(r['id'],r['condition']):r for r in read(RESULT/f'reader-{stem}{suff}.jsonl')}; rows=[r for r in all_nested if r['sample']==label]; n=len(rows)
            a=np.array([original[r['id'],'medium']['f1'] for r in rows]); b=np.array([r['f1'] for r in rows]); ix=np.random.default_rng(55402).integers(n,size=(5000,n))
            out[scale][label]={'n':n,'medium_f1':float(a.mean()),'nested_f1':float(b.mean()),'difference':ci_pair(b,a,ix)}
    dump(RESULT/'packing-readers.json',out)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--with-readers',action='store_true'); a=p.parse_args(); print(coverage())
    if a.with_readers: readers()
