"""Post-hoc stability study on the already locked prompts. Never select another model here."""
from paths16 import *
import lab16 as l,test16 as test,outcomes16 as score
from fit16 import binding
def plan():
    return freeze(OUT/'fixed-plan.json',dict(script=sha(H/'fixed16.py'),pick=sha(OUT/'pick.json'),transfer=sha(OUT/'test-plan.json'),
        trigger='In the first 78 matched responses from the released and no-op adaptive configurations, 12 mechanical outcomes differed. Their deterministic isolated position probe had matched. The active expert cache and executable can both vary. Freeze expert placement to examine stability on the complete shared task set, without changing the choice of weights.',
        method='All 92 cases and original settings, except fixed 512 resident slots (using the prior supported calibration route). Stock and no-op rebuild controls bookend the sequence. Verify actual slots before each call. Use the original score, no retuning. This is a sensitivity study, not another independent transfer set.',
        order=['noop','direction','learned','stock']))
def run():
    assert plan()==sha(OUT/'fixed-plan.json')
    winner=test.check()
    original=l.st.instance
    def controlled(folder,**kw):
        kw.update(fixed=True,capacity=512)
        return original(folder,**kw)
    l.st.instance=controlled
    items=test.inputs()
    with l.st.reserve('fixed')as root:
        for tag in read(OUT/'fixed-plan.json')['order']:
            d=root/tag
            if (d/'done.json').is_file():continue
            bind=None if tag=='stock'else binding(winner if tag=='learned'else tag)
            with l.serve(root,tag,bind,tag=='stock')as z:
                assert z['config']['slots']==512 and z['config']['fixed']
                replies=[test.ask(z,dict(id='warmup',messages=[dict(role='user',content='Write the word Ready once and nothing else.')]))]
                for j,ind in enumerate(test.order()):
                    if (H/'pause').exists():raise RuntimeError('Pause')
                    replies.append(test.ask(z,items[ind]))
                    save(d/'visible.json',replies)
                    if (j+1)%30==0:print(tag,len(replies)-1,now(),flush=True)
            usage=[{name:v[name]for name in ('prompt_tokens','completion_tokens','prefill_ms','decode_ms','cached_tokens','finish')}for line in(d/'usage.json').read_bytes().splitlines()if line.strip()for v in [json.loads(line)]]
            for ans,u in zip(replies,usage,strict=True):assert (ans['prompt'],ans['out'],0)==(u['prompt_tokens'],u['completion_tokens'],u['cached_tokens'])
            f=OUT/('fixed-'+tag+'.json')
            save(f,dict(config=read(d/'config.json'),rows=replies,ledger=usage,overlay=sha(bind)if bind else None))
            save(d/'done.json',dict(at=now(),sha=sha(f)))
    print('Fixed-placement sensitivity complete',now())
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
