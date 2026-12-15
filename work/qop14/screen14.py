"""Paired policy and refill screen. All calls use the same CUDA program and stock model."""
from paths14 import *
import gzip
ORDER=['midpart','low','static4','lowpart','mid','static2']
LADDER=[2049,1024,3071,512,4096,1536,2560,2048]
def inputs():
    raw=gzip.decompress((OLD/'threshold-inputs.gz').read_bytes())
    assert digest(raw)==read(P/'threshold-inputs.json')['digest']
    jobs=json.loads(raw)
    for r in [1,2]:
        ref=jobs[f'memo{r}-2048']
        jobs[f'memo{r}-2049']=dict(text=ref['text'].replace('Index footer:','Index footer: ok'),expected=ref['expected'])
    return jobs
def plan():
    import lab14 as l
    return freeze(OUT/'screen-plan.json',dict(source=sha(H/'screen14.py'),host=sha(H/'lab14.py'),grade=sha(H/'analysis14.py'),engine=sha(l.DELTA),patch=sha(OUT/'delta.patch'),
       cases=digest(enc(inputs())),order=ORDER,settings=l.MODES,policy='Compare 2048 ready, 4096 for >2048 new tokens against 512 ready, 4096 for >=1024, each with original full pool copies vs partial host refill, plus static controls. Measure total time on an identical mix with warmup excluded. Two mirrored sequences. Follow with a 32768-token read, look-up and editing handover. No profile crosses a condition.',
       decision='Rank dynamic arms with all 18 content checks right, prefixes reused, expected switches and no fallback on total measured request seconds. New read sizes span 512 to 4096, including the 2048 plus one boundary. Include a writing probe outside the grade. Record host transfer bytes, switch time, latency and generated tokens separately. Test the best eligible partial version against both static controls on a new 131072-token file even if a full variant is faster. No promotion on one project. The named control tasks already appeared in earlier development.',
       metrics='Report incremental effects separately per standby size and interaction on common requests. A shorter elapsed time with different output lengths is not necessarily a throughput gain. A fallback or failed record disqualifies a winner. Pilot GPU readback is excluded from timings. No timing threshold changes after seeing results.'))
WRITE='Write a short operating note for the three sites from the signed clearance entries. Use a heading and three paragraphs. State what each code covers and how a later shift should use the record. Preserve exact identifiers. Stay within 250 words.'
def launch():
    import lab14 as l,analysis14 as a
    assert plan()==sha(OUT/'screen-plan.json')
    docs=l.t.b.documents();jobs=inputs()
    with l.stock.reserve('screen')as root:
        for m in ORDER:
            with l.server(root/m,m)as z:
                t=l.t;t.primer(z)
                for i,seq in [(1,LADDER),(2,reversed(LADDER))]:
                    for n in seq:
                        name=f'memo{i}-{n}'
                        reply=t.send(z,name,t.b.full(jobs[name]['text']),32,True)
                        assert reply['input_count']==n
                x,y,msg=t.longpair(z,docs,32768)
                r=t.send(z,'writing',msg+[dict(role='user',content=WRITE)],256)
                assert r['cache']>=y['prompt_tokens']-8
    d=l.collect('screen')
    score=a.screen(d)
    save(OUT/'screen-results.json',score)
    print('Results',score['chosen'],[(k,round(v['wall'],3),v['passed'],v['switches'])for k,v in score['table'].items()],flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:launch()
    else:print(plan())
