"""Verify the released numerical results, protocol hashes and optional source-level reader grades."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
from corpus import ROOT,RESULT,H,music,longmem
from analyze import read
from reader import SYSTEM,norm,score,user_text,year_cases

LOCKS={'protocol.txt':'ff57f5c4aa58368eafd393bf69bd68307a95fb1475d47e13ba5cf49cba8cb2e4','intersections-plan.txt':'18262a3d0eeb05937d8d3e51515f1644c0c8f4bcb55d1c690f5cce979d31b5da','reader-replication-plan.txt':'d224d6fd0a95c9a37fe88dbd9d661fc781d2c71167ffc2bce38d5ec17914581e','locality-successor-plan.txt':'21c508cdaA580D29CEEA4C6137030E068DC48D817674BE5A573D1C8B166AE50A'.lower(),'answer-routing-plan.txt':'ae0fc854904a90f4e470784a891eeeCAE526993F07098932CEB2858A79C2DD46'.lower()}


def basics():
    for filename,sha in LOCKS.items(): assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==sha,(filename,sha)
    sources=json.loads((ROOT/'literature.json').read_text(encoding='utf-8')); assert len({x['url'] for x in sources})==len(sources)==40
    ids={}
    for label,n in [('mem',470),('music',240),('audit',240)]:
        base=read(RESULT/f'{label}.jsonl'); packed=read(RESULT/f'{label}-packing.jsonl'); assert len(base)==len(packed)==n
        ids[label]={r['id'] for r in base}; assert len(ids[label])==n
        for a,b in zip(base,packed,strict=True):
            assert a['id']==b['id'] and all(a['packets'][k]==b['packets'][k] for k in a['packets']); gold=set(a['gold']); assert gold
            for k,selected in b['packets'].items():
                assert len(selected)==len(set(selected)); assert int(gold<=set(selected))==b['complete'][k]
                cap=768 if 'medium' in k else 1536 if 'large' in k else 512; assert 0<b['tokens'][k]<=cap
            assert set(b['packets']['small'])<=set(b['packets']['nested_medium'])<=set(b['packets']['ladder_large'])
    assert ids['music'].isdisjoint(ids['audit'])
    for group,n in [('locality',25),('locality-successor',15),('contrast',20)]:
        train=[json.loads(p.read_text()) for p in (RESULT/group).glob('*.json')]; assert len(train)==n
        for seed in {x['seed'] for x in train}:
            chunk=[r for r in train if r['seed']==seed]; assert len({r['corpus_sha256'] for r in chunk})==len({r['shared_init_sha256'] for r in chunk})==1
            for r in chunk: assert r['step']==4096 and r['tokens']==1966080 and r['n_test_worlds']==1188
    generated=0
    for suff in ('','-7b'):
        for stem,n in [('qa',576),('years',192),('audit',720),('nested',336),('mem',567)]:
            rows=read(RESULT/f'reader-{stem}{suff}.jsonl'); assert len(rows)==len({(r['id'],r['condition']) for r in rows})==n
            assert all(r['usage']['prompt_tokens']<8192 and r['usage']['completion_tokens']<=48 for r in rows)
            generated+=len(rows)
    assert generated==4782
    pairs=read(RESULT/'paired-interventions.jsonl'); assert Counter(x['kind'] for x in pairs)=={'reading_packet':1920,'packing_rule':672,'memory_reading':756,'year_intervention':288,'serving_state':48,'packing_and_cache':96}
    assert len(pairs)==3780
    s=json.loads((RESULT/'selection-results.json').read_text()); assert s['mem']['n']==282 and s['fit_n']==188
    print('Validated 950 input dossiers, 60 paired training runs, 4,782 graded generations, 3,780 paired comparisons, frozen design hashes and 40 unique sources.')


def source_checks():
    memory={q.id:q for q in longmem()[0]}; panels={k:{c.id:c for c in music(offset=off)[0]} for k,off in [('music',0),('audit',240)]};
    ranks={k:{r['id']:r for r in read(RESULT/f'{k}-packing.jsonl')} for k in ('music','audit','mem')}
    yr={i:(q,old,new,modes) for i,q,old,new,modes in year_cases()[0]}
    for suff in ('','-7b'):
        for stem in ('qa','audit','nested','mem','years'):
            for r in read(RESULT/f'reader-{stem}{suff}.jsonl'):
                uid=r['id']; mode=r['condition']
                if stem=='years':
                    question,old,new,modes=yr[uid]; notes=modes[mode]; assert r['correct']==int(norm(r['prediction'])==(new if mode=='target' else old))
                else:
                    name='mem' if stem=='mem' else r['sample'] if stem=='nested' else 'audit' if stem=='audit' else 'music'; c=memory[uid] if name=='mem' else panels[name][uid]
                    q=ranks[name][uid]; selected=q['gold'] if mode=='gold' else range(len(c.docs)) if mode=='full' else [] if mode=='closed' else q['packets'][mode]
                    notes=''.join(c.docs[i].display for i in selected); question=c.query if name=='mem' else c.question
                    expect=score(r['prediction'],c.answers); assert expect['em']==r['em'] and abs(expect['f1']-r['f1'])<1e-10
                assert r['prompt_sha256']==H(SYSTEM+'\n'+user_text(notes,question))
    print('Reconstructed and hash-matched all 4,782 actual reader prompts and independently rescored every saved answer against the pinned source data.')


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--with-data',action='store_true'); a=p.parse_args(); basics()
    if a.with_data:source_checks()
