"""Unretuned order sensitivity test for the unexpectedly large first adaptive difference."""
from paths16 import *
import lab16 as l,test16 as test,outcomes16 as o,random
from fit16 import binding
def order():
    a=list(range(64));random.Random(942731).shuffle(a);return a
def plan():
    return freeze(OUT/'repeat-plan.json',dict(driver=sha(H/'repeat16.py'),pick=sha(OUT/'pick.json'),test=sha(OUT/'test-plan.json'),
        reason='After seeing 35/64 learned and 26/64 on both untrained full-reply runs, and before the fixed-placement outcome, measure sensitivity to prompt order in normal adaptive generation. The selection stays frozen. These are the same exposed test prompts, not more independent cases.',
        engines=['direction','learned','noop'],order=order(),settings='Same isolated 135168 context, ordinary adaptive cache, no per-user data, no thinking or tools. One warmup in each new process. Same 64 prompt bytes. Reverse engine order and use another shared task order. Report any interaction with position and task. Recheck the two main thresholds of at least four deliveries and two pairs over no-op plus a positive difference over direction. Do not count this as a fresh confirmatory set.'))
def evaluate():
    items=test.inputs()[:64]
    bank={v['id']:v for v in items}
    scores={};matrix={}
    for tag in read(OUT/'repeat-plan.json')['engines']:
        data=read(OUT/('repeat-'+tag+'.json'))
        rr=[o.answer(z,bank[z['id']])for z in data['rows'][1:]]
        scores[tag]=o.group(items,rr)
        matrix[tag]={r['id']:r for r in rr}
    return dict(table=scores,matrix=matrix,change={k:o.compare(matrix['noop'],matrix[k],items)for k in ['learned','direction']},
            interval=o.bootstrap(matrix,items))
def run():
    assert plan()==sha(OUT/'repeat-plan.json')
    winner=test.check();items=test.inputs()
    with l.st.reserve('repeat')as root:
        for tag in read(OUT/'repeat-plan.json')['engines']:
            d=root/tag
            if (d/'done.json').exists():continue
            bind=binding(winner if tag=='learned'else tag)
            with l.serve(root,tag,bind)as z:
                rr=[test.ask(z,dict(id='warmup',messages=[dict(role='user',content='Write the word Ready once and nothing else.')]))]
                for j,i in enumerate(order()):
                    if (H/'pause').exists():raise RuntimeError('Pause')
                    rr.append(test.ask(z,items[i]))
                    save(d/'visible.json',rr)
                    if (j+1)%32==0:print(tag,j+1,now(),flush=True)
            ledger=[{k:v[k]for k in ('prompt_tokens','completion_tokens','cached_tokens','prefill_ms','decode_ms','finish')}for line in (d/'usage.json').read_bytes().splitlines()if line.strip()for v in [json.loads(line)]]
            for r,k in zip(rr,ledger,strict=True):assert (r['prompt'],r['out'],0)==(k['prompt_tokens'],k['completion_tokens'],k['cached_tokens'])
            f=OUT/('repeat-'+tag+'.json')
            save(f,dict(config=read(d/'config.json'),rows=rr,ledger=ledger,overlay=sha(bind)))
            save(d/'done.json',dict(sha=sha(f),at=now()))
    v=evaluate();save(OUT/'repeat-results.json',v)
    for k,q in v['table'].items():print(k,q['correct'],q['both'],round(q['seconds'],2),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
