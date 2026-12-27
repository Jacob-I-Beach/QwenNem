"""Offline secondary evaluations."""
from statistics import median
from collections import Counter
def menu_summary(rows):
    out={}
    for mode in ('single-cue','single-plain','wide-cue','wide-plain'):
        rs=[r for r in rows if r['arm']==mode]
        required=[r for r in rs if r['needed']]
        settled=[r for r in rs if not r['needed']]
        out[mode]=dict(n=len(rs),required_n=len(required),needed=sum(r['route'] for r in required),
            already_answerable=len(settled),extra=sum(bool(r['calls'])for r in settled),calls=sum(len(r['calls'])for r in rs),
            main=sum(r['core']for r in rs),complete=sum(r['passed']for r in rs),elapsed_ms=sum(r['ms']for r in rs),
            prior_overrides=sum(not r['core'] for r in rs if r['id']in ('flume1','wren1')))
    return out
def repair_summary(rows):
    overview={}
    for arm in ('neutral','challenge'):
        rs=[r for r in rows if r['arm']==arm]
        ok=[r for r in rs if r['passed']]
        overview[arm]=dict(n=len(rs),corrected=[r['id']for r in ok if not r['initial']],retained=[r['id']for r in ok if r['initial']],
            lost=[r['id']for r in rs if r['initial']and not r['passed']],passed=len(ok),ms=sum(r['ms'] for r in rs),
            prior_ms=sum(r['first_ms'] for r in rs),within_original_budget=sum(v['first_ms']+v['ms']<=90000 for v in ok))
    return overview
def choice_summary(rows):
    groups={}
    for domain in ('group','weight'):
        for mode in ('none','high'):
            rs=[r for r in rows if r['effort']==mode and r['domain']==domain]
            groups[domain+'-'+mode]=dict(n=len(rs),strict=sum(r['strict']for r in rs),meaning=sum(r['meaning']for r in rs),
             with_extras=sum(bool(r['reply']) and r['reply']not in ('1','2') for r in rs),
             limit=sum(r['usage']['finish']=='length'for r in rs),total_ms=sum(r['ms']for r in rs),median_ms=median(r['ms']for r in rs))
    return groups
def deeper(raw):
    metrics={}
    for label in ['four','matched','stock']:
        a=[d for d in raw['precision']if d['variant']==label]
        if not a:continue
        metrics[label]=dict(n=len(a),top_agreement=sum(q['top']==q['native_top'] for q in a),
           pair_agreement=sum((q['native_gap']>0)==(q['gap']>0) for q in a),
           median_gap_error=median(abs(q['native_gap']-q['gap'])for q in a),
           median_state_35=median(q['r35']for q in a),median_state_39=median(q['r39']for q in a))
    return metrics
