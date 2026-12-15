"""Locked, blind transfer scoring with native model generation. Reuses the original GPU and its two checkpoint shards."""
from paths16 import *
import random,collections
import design16 as design,lab16 as lab
from fit16 import binding,assess,margin
STAGES=['stock','noop','learned','direction']
def inputs():
    b=design.bank()
    assert all(digest(enc(v))==read(OUT/'plan.json')['splits'][k]['sha'] for k,v in b.items())
    return b['transfer']+b['format']+b['retention']
def order():
    ids=list(range(92));random.Random(22197).shuffle(ids);return ids
def plan():
    return freeze(OUT/'test-plan.json',dict(original=sha(OUT/'plan.json'),validation=sha(OUT/'validation-plan.json'),driver=sha(H/'test16.py'),
      order=order(),engines=STAGES,protocol='Fixed expert placement with MTP off for position probes. For delivery, ordinary adaptive CUDA with MTP1, 135168 positions, 2048 read chunk, 8 workers, Q8 KV, no parked slots, no auxiliary thinking or tools. At temperature zero request 64 tokens per answer, no answer constraint. One primer and an erased slot on every request. Hold order identical between arms. Run the original released executable as a second untrained reference. Primary comparison is same-built no-op vs learned vs direction control. Track disagreements between the untrained runs. The venue is an isolated text-only API. Do not report native Desktop parity.',
      standard='Normalized full response only. Strip outer spaces, emphasis, quotes, backticks, an optional final period and case. No additional prose allowed. Require stop. Report literal equality separately. Pair success requires both sides. Report gains and regressions. Do not tune on these cases. One prompt per surface and no majority vote. First-token paired probability is an offline diagnostic. Never supply the alternatives to the generator except where already part of the question.',
      representation='Project a simple linear ridge contrast trained on the two sides of the 40 training pairs separately for quantity vs decision. Rank the two states on held-out pairs. Inspect predeclared layer 24 and the 8,16,32,35,37,38,39 diagnostics separately, raw routing scores, hidden inputs, shared features, prompt words and length. No representations are supervised on test prompts. These tasks encode side, not actual preference, causality or general ability.'))
def check():
    assert plan()==sha(OUT/'test-plan.json')
    p=read(OUT/'pick.json')
    assert p['scores']==sha(OUT/'validation.json')
    for k,f in [(p['model'],'chosen_digest'),('direction','control_digest')]:assert sha(binding(k).parent/'expert.q8')==p[f]
    return p['model']
def probes():
    winner=check()
    items=inputs();save(OUT/'transfer-inputs.json',items)
    with lab.st.reserve('probe-transfer')as root:
        for tag in ['noop','learned','direction']:
            d=lab.invoke(root,tag,items,features=tag=='noop',binding=binding(winner if tag=='learned'else tag))
            logs=lab.load(d)
            print('Token comparison',tag,assess(logs[:64],items[:64]),now(),flush=True)
def query(item):
    return dict(model='qwen4-local',messages=item['messages'],temperature=0,seed=84751,max_tokens=64,
           stream=False,reasoning_effort='none',chat_template_kwargs={'enable_thinking':False})
def ask(z,item):
    lab.st.idle()
    z['call']('/slots/0?action=erase',{},timeout=60)
    q=query(item)
    t=time.monotonic()
    r=z['call']('/v1/chat/completions',q,timeout=90)
    wall=time.monotonic()-t
    choice=r['choices'][0];u=r['usage'];tim=r['timings']
    s=choice['message']['content']or''
    assert '<think>'not in s and not choice['message'].get('reasoning_content')and not tim.get('cache_n',0)
    return dict(id=item['id'],input_sha=digest(enc(q)),text=s,reply_sha=digest(s.encode()),stop=choice['finish_reason'],
      prompt=u['prompt_tokens'],out=u['completion_tokens'],read_s=tim['prompt_ms']*.001,write_s=tim['predicted_ms']*.001,wall_s=wall)
def generate():
    winner=check();bank=inputs()
    primer=dict(id='warmup',messages=[dict(role='user',content='Write the word Ready once and nothing else.')])
    with lab.st.reserve('generation')as root:
        for k in STAGES:
            d=root/k
            if (d/'done.json').is_file():continue
            m=None if k=='stock'else binding(winner if k=='learned'else k)
            with lab.serve(root,k,m,k=='stock')as z:
                q=[ask(z,primer)]
                for i,j in enumerate(order()):
                    if (H/'pause').exists():raise RuntimeError('Pause')
                    q.append(ask(z,bank[j]))
                    save(d/'visible.json',q)
                    if (i+1)%20==0:print('Responses',k,i+1,now(),flush=True)
            usage=[{name:v[name]for name in ('prompt_tokens','completion_tokens','prefill_ms','decode_ms','cached_tokens','finish')}for line in(d/'usage.json').read_bytes().splitlines()if line.strip()for v in [json.loads(line)]]
            for r,l in zip(q,usage,strict=True):assert (r['prompt'],r['out'],0)==(l['prompt_tokens'],l['completion_tokens'],l['cached_tokens'])
            save(OUT/('answers-'+k+'.json'),dict(config=read(d/'config.json'),rows=q,ledger=usage,overlay=sha(m)if m else None))
            save(d/'done.json',dict(at=now(),digest=sha(OUT/('answers-'+k+'.json'))))
            print('Verified',k,len(q)-1,'answers',now(),flush=True)
if __name__=='__main__':
    if '--probe'in sys.argv:probes()
    elif '--generate'in sys.argv:generate()
    elif '--live'in sys.argv:probes();generate()
    else:print(plan())
