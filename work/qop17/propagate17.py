"""Secondary look at a natural formatting token. Score the number immediately after the marker."""
from paths17 import *
import cases17 as cases,pilot17 as pl
CHOICE=[('all16',6,16),('all23',6,23),('all24',6,24),('all25',6,25),('all28',6,28),('all32',6,32),('all36',6,36),('all39',6,39),
 ('shared24',4,24),('input24',3,24),('mixer24',2,24),('ffn24',5,24)]
def items():
    return [dict(t,lag=1)for t in cases.prompt_follow()if t['kind']=='quantity']
def plan():
    raw=read(OUT/'new-activation.json');marker=read(OUT/'format-activation.json')
    a={x['id']:pl.scores(x)for x in raw['interventions']};codes={x['id']:x['suffix']for x in marker['baseline']}
    assert all(codes[x['id']]==[332]for x in items()) and sum(a[x['id']]['base']['best']==332 for x in items())==11
    return freeze(OUT/'propagation-plan.json',dict(source=sha(H/'propagate17.py'),previous=sha(OUT/'format-activation.json'),cases=items(),probes=CHOICE,
        purpose='Eleven of twelve quantity cases from the earlier preselected timing subset naturally chose token 332 (two asterisks) first with the one-token split. Twelve of twelve did so with the two-token split. Keep all twelve, explicitly marking the forced case. Interchange the activation immediately before that marker while forcing it, or immediately after it. Reuse existing paired states. This is a post-hoc diagnostic on exposed cases.',
        comparisons='For each layer report the number where the original-marker swap preserves the initial leading token, and movement on the score for the following number. Compare the existing post-marker replay on identical IDs. Different batching of the prefix can change the score, so retain both baselines. Do not interpret forcing a marker as an improvement.'))
def patches():
    import lab17
    data=pl.full(lab17.D/'activations'/'new')
    keys={u['id']:j for j,u in enumerate(cases.new())}
    def gen(item):
        ix=keys[item['id']]
        yield 6,24,'sham',pl.frame(data,ix,24)
        for tag,op,k in CHOICE:yield op,k,tag,pl.frame(data,ix^1,k)
    return gen
def audit(rows):
    before={x['id']:pl.scores(x)for x in read(OUT/'new-activation.json')['interventions']}
    after={x['id']:pl.scores(x)for x in read(OUT/'format-activation.json')['interventions']}
    here={x['id']:pl.scores(x)for x in rows}
    ids=list(here)
    assert [v['id']for v in items()]==ids
    assert all(t['suffix'][-1]==332 for t in rows)
    assert all(v['base']==v['sham']==v['restore'] for v in here.values())
    def response(q,tag):
        return dict(mean_shift=statistics.mean(q[u]['base']['margin']-q[u][tag]['margin']for u in ids),
            preferred=sum(q[u][tag]['margin']>0 for u in ids),
            top=sum(q[u][tag]['best']==q[u][tag]['labels'][0]for u in ids),flipped=sum((q[u]['base']['margin']>0)!=(q[u][tag]['margin']>0)for u in ids))
    return dict(same_baseline=sum(here[i]['base']['hash']==after[i]['base']['hash'] for i in ids),
       avg_baseline_gap=statistics.mean(abs(here[u]['base']['margin']-after[u]['base']['margin'])for u in ids),
       table={tag:dict(before=response(before,tag),marker_retained=sum(before[i][tag]['best']==332 for i in ids),through=response(here,tag),after=response(after,tag))for tag in ['base']+[e[0]for e in CHOICE]})
def live():
    import lab17 as lab
    assert plan()==sha(OUT/'propagation-plan.json')
    with lab.st.reserve('propagation')as root:
        results=lab.experiment(root,'lagged',items(),patches())
    scores=audit(results)
    save(OUT/'propagation.json',dict(raw=results,scores=scores,receipt=read(root/'lagged/receipt.json')))
    print(scores['same_baseline'],scores['avg_baseline_gap'])
    for k,v in scores['table'].items():print(k,v['marker_retained'],[round(v[j]['mean_shift'],3)for j in ('before','through','after')])
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:print(plan())
