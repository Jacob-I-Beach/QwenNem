"""Sessions on two synthetic archives, with an independently frozen transfer archive and alternating control order."""
from paths13 import *
import gzip
import test13 as t,grade13 as g,revised13 as rev,archives13 as new
ORDER=[('A','static2'),('A','chosen'),('A','static4'),('B','static4'),('B','chosen'),('B','static2')]
VERIFY='Using the original signed codes for all three sites, add the three numeric suffixes as ordinary decimal integers. State only the sum as digits and the site with the largest suffix.'
WRITE='Write about 350 words for the next shift. Give three sections, one per site, describing the signed entries and how to distinguish them from drafts or old records. Stay faithful to the archive. Never invent a date, responsible person or identifier. Avoid tables.'
def design():
    return freeze(OUT/'long-design.json',dict(scripts={p:sha(H/p)for p in ['long13.py','archives13.py','test13.py','grade13.py','revised13.py']},
        revision=sha(OUT/'screen-revision.json'),source=sha(OUT/'flex.patch'),engine=sha(H/'flex.exe'),prior_archive=read(O/'Qwen4-clarification-4060/input-control.json')['items']['131072']['text'],
        order=ORDER,inputs='Two independent 131072-token synthetic archives, each in fresh processes. A is the original benchmark. B has drafts, a signed replacement, different topics and new supporting records. The archived slots start empty. Preserve exact prompts, model weights, template, altered engine binary, 8 CPU workers, MTP1, 135168 positions and Q8 cache. The two static controls and the selected dynamic candidate all use adaptive placement. Initial available VRAM can differ and is recorded. Switch thresholds count uncached tokens only. Profile setup is excluded from request time.',
        transfer='Freeze before any long run. Select from 32K only. Reverse static order on B. Data roles are synthetic. Measure first text, decode and time to the final token including reallocation, cached follow-ups, expert and draft counts. A requests the three original clearance codes, a site lookup and a cross-record sum. B requires the three signed current identifiers and a superseded numeric suffix. Score those fields separately. No answer-quality claim for capped prose. Use a 384-token report continuation for writing speed and a 256-token count as a predictable control, each after the short follow-ups. Track reuse and token caps. No inference from one document to the whole task distribution.',
        test='A practical combination for this pilot needs, on BOTH archives, first visible text no more than 5% slower than static 4096 and at least 10% sooner than static 2048, weighted prose throughput at least 95% of static 2048 (cold answer + writing continuation), no loss on required fields vs the better control, retained prefixes on subsequent messages, and actual return of at least 250 expert slots. All savings must include transition time. A gain permits replication only. No daily promotion.',
        fallback='No deleting or editing manual content. Stop on an engine error, service overlap, or cache state mismatch. Keep misses. Timing variance, finite testing and repeated anchors require subsequent independent work.'))
def chat(z,mode,archive):
    t.primer(z)
    start=t.b.documents()[131072]if archive=='A'else new.get(z)
    m=t.b.full(start)
    first=t.send(z,'cold131072-1'if archive=='A'else 'context131072-1',m,160,True)
    assert first['input_count']==first['prompt_tokens']==131072
    follow=[('warm131072-1',t.b.FOCUS,50),('verify1',VERIFY,64)]if archive=='A'else [('audit1',new.QUESTION,60)]
    follow+=[('write1',WRITE,384),('gen1',t.b.LONG,256)]
    last=first
    for key,question,cap in follow:
        m=m+[dict(role='assistant',content=last['answer']),dict(role='user',content=question)]
        result=t.send(z,key,m,cap)
        assert result['cache']>=last['prompt_tokens']-8,(key,result['cache'],last['prompt_tokens'])
        last=result
def launch():
    assert design()==sha(OUT/'long-design.json')
    assert g.screen(read(OUT/'revised.json'))==read(OUT/'screen-results.json')
    pick=read(OUT/'screen-results.json')['selected']
    assert pick in ('compact','dynamic')
    rev.attach()
    group='long'
    with t.stock.reserve(group)as parent:
        for char,name in ORDER:
            key=pick if name=='chosen'else name
            target=parent/(char+'-'+key)
            if (target/'ready.json').exists():continue
            assert not target.exists()
            with t.serve(target,key)as z:chat(z,key,char)
            events=t.phases(target)
            save(target/'phases.json',events)
            print('Phase events',char,key,[(r['event'],r.get('slots'),r.get('total_ms'))for r in events],flush=True)
            if key==pick:
                assert sum(q['event']=='in'for q in events)==sum(q['event']=='out'for q in events)==1
                assert all(q.get('new',0)<3072 for q in events if q['event']=='keep')
            save(target/'ready.json',dict(done=True,at=now()))
    print('Long study complete.',now(),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:launch()
    else:print(design())
