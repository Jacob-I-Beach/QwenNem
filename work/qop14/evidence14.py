"""CPU audit. Verify stored replies, rendered request hashes, actual observations and usage without calling Qwen."""
from paths14 import *
import grade13 as g,archive14 as arc,analysis14 as a,screen14 as s,run14 as r,cases14 as c,tools14 as ops,judge14 as judge
def model_inputs(rec):
    # Every request built from recorded tool messages, visible output and the locked public task.
    tasks={t['id']:t for t in c.tasks()};allcalls=[]
    assert list(rec)==list(r.order())
    for name,job in rec.items():
        assert list(job)==r.order()[name]
        t=tasks[name]
        for arm,v in job.items():
            direct=job['direct'];guided=ops.guided(t);review=arm in ['review','checked'];optional=arm in ['optional','extra_tools']
            if v['inherited']:
                assert review and not guided and v==dict(direct,arm=arm,inherited=True,calls=[])
                continue
            tokens=direct['tokens']if review else 0
            paid=direct['wall'] if review else 0
            msg=r.base(t);events=v['events'];j=0
            if review:
                if arm=='checked':
                    e,=events
                    assert (e['tool'],e['args'])==guided and e['by']=='researcher'
                    j=1
                else:assert not events
                msg=r.feedback(t,direct,events)
            for e in events:assert ops.execute(t,e['tool'],e['args'])==e['result']
            for i,call in enumerate(v['calls']):
                allcalls.append(call)
                if i==0:assert not call['cached']
                request=r.request(msg,arm in ('extra','extra_tools'),optional,1280-tokens)
                assert digest(enc(request))==call['request'],(name,arm,i)
                assert call['effort']==request['reasoning_effort'] and call['limit']==request['max_tokens']
                tokens+=call['output'];paid+=call['elapsed']
                msg.append(call['message'])
                for tool in call['message'].get('tool_calls',[]):
                    if v['status']=='tool_limit'and j>=len(events):break
                    f=tool['function'];e=events[j];j+=1
                    try:args=json.loads(f['arguments'])if isinstance(f['arguments'],str)else f['arguments']
                    except (json.JSONDecodeError,KeyError):args=None
                    assert optional and e['args']==args and e['tool']==f['name'] and e['by']=='student'
                    msg.append(dict(role='tool',tool_call_id=tool['id'],content=enc(e['result']).decode()))
            assert v['tokens']==tokens and len(events)==j and v['wall']+.001>=paid
            if v['status']=='answer':
                assert v['answer']==msg[-1]['content'] and msg[-1]['role']=='assistant'
    return allcalls
def verify_gpu():
    import gzip
    stats={};joined=0
    for name in ['pilot','screen','archive','judgment','follow','joint','withdrawal']:
        d=read(OUT/(name+'.json'))
        for when in ['before','restored']:
            env=d[when]['state'];assert env['device']=='NVIDIA GeForce RTX 4060' and env['ctx']==135168 and not env['busy']and not env['unloaded']and not env['loading']
        if name not in ('judgment','follow','joint','withdrawal'):g.assess(d)
        n=0
        for key,q in d['conditions'].items():
            cfg=q['config']
            want=read(P/'screen-plan.json')['release']if key=='release'else read(P/'flex-build.json')['digest']if key=='previous'else read(OUT/'delta-build.json')['digest']
            assert cfg['engine']==want and cfg['threads']==8 and cfg['kv']=='q8'and cfg['mtp']==1 and cfg['ctx']==135168
            if name not in ('judgment','follow','joint','withdrawal'):a.link(q)
            for x,lg in zip(q['rows'],q['ledger']):
                assert x['reply_sha']==digest(x['answer'].encode())
                assert (x['prompt_tokens'],x['cache'],x['output_count'])==(lg['prompt_tokens'],lg['cached_tokens'],lg['completion_tokens'])
                assert x['input_count']+x['cache']==x['prompt_tokens']
                assert abs(x['decode_s']*1000-lg['decode_ms'])<1 and abs(x['prefill_s']*1000-lg['prefill_ms'])<1
                folder='follow-retry'if name=='follow'and(OUT/'transport.json').exists()else name
                samples=read(H/'measure'/folder/key/(x['tag']+'-samples.json'))
                assert digest(enc(samples))==x['telemetry_hash']
                joined+=len(samples)
                if name=='archive'and x['tag']!='primer':
                    if x['tag']=='active':
                        seq=iter(arc.sequence(*arc.texts(read(OUT/'archive-input.json'))))
                        conv=[dict(role='system',content=arc.SYSTEM)]
                    tag,txt,cap=next(seq)
                    assert tag==x['tag']
                    conv.append(dict(role='user',content=txt))
                    assert digest(enc(dict(model='qwen4-local',messages=conv,max_tokens=cap,temperature=0,seed=84751,reasoning_effort='none',chat_template_kwargs={'enable_thinking':False},stream=True,stream_options={'include_usage':True})))==x['payload']
                    conv.append(dict(role='assistant',content=x['answer']))
            n+=len(q['ledger'])
        stats[name]=n
    return stats,joined
def verify():
    if not __debug__:raise RuntimeError('Run without python optimization')
    checksums=ROOT/'package-sha.json'
    if checksums.exists():
        for k,v in read(checksums).items():
            f=(ROOT/k).resolve();assert f.is_relative_to(ROOT.resolve())and sha(f)==v,k
    plan=read(OUT/'screen-plan.json')
    assert sha(H/'screen14.py')==plan['source']and sha(H/'lab14.py')==plan['host']and sha(H/'analysis14.py')==plan['grade']
    assert plan['patch']==sha(OUT/'delta.patch')==read(OUT/'delta-build.json')['patch']
    assert plan['engine']==read(OUT/'delta-build.json')['digest']
    assert plan['cases']==digest(enc(s.inputs()))and plan['order']==s.ORDER
    adj=read(OUT/'archive-design.json')
    assert adj['script']==sha(H/'archive14.py')and adj['screen']==sha(OUT/'screen-plan.json')
    p=read(OUT/'verification-plan.json')
    assert p['cases']==c.tasks()and p['tools']==ops.TOOLS and p['order']==r.order()
    for k,v in p['scripts'].items():assert sha(H/k)==v
    assert c.key_tests(p['cases'])and ops.tests(p['cases'])
    stats,samples=verify_gpu()
    pilot=read(OUT/'pilot.json')['conditions']
    assert all(len({pilot[k]['rows'][j]['reply_sha']for k in ['previous','release','static2']})==1 for j in range(3))
    pools=[e for k,v in pilot.items()for e in v['pools']]
    assert all(x['checked']==x['after']for x in pools)and len(pools)>=10
    assert any(v['fallback']for v in pilot['forced']['pools'])
    assert a.screen(read(OUT/'screen.json'))==read(OUT/'screen-results.json')
    assert arc.evaluate(read(OUT/'archive.json'))==read(OUT/'archive-results.json')
    data=read(OUT/'verification.json');calls=model_inputs(data)
    assert judge.aggregate(data)==read(OUT/'verification-results.json')
    import teach14,reviews14
    assert teach14.prepare()==read(OUT/'teaching-candidates.json')
    assert reviews14.review()==read(OUT/'review.json')['reviewed']
    ledger=read(OUT/'judgment.json')['conditions']['release']['ledger'][1:]
    for x,y in zip(calls,ledger,strict=True):
        assert (x['input'],x['output'],x['cached'])==(y['prompt_tokens'],y['completion_tokens'],y['cached_tokens'])
        assert abs(x['read_ms']-y['prefill_ms'])<1 and abs(x['write_ms']-y['decode_ms'])<1
    import replaycheck14,report14,page14
    import jointcheck14
    extra=replaycheck14.verify()
    print('Linked operation calls',jointcheck14.verify())
    import transfer14
    print('Direct transfer and tool withdrawal calls',transfer14.verify())
    assert report14.summarize().encode()==(OUT/'report.md').read_bytes()
    assert page14.render().encode()==(OUT/'explorer.html').read_bytes()
    assert read(OUT/'ui.json')['sha']==sha(OUT/'explorer.html')
    print('Verified',stats,sum(stats.values()),'model requests,',samples,'resource samples,',len(calls),'verification rounds,',extra,'ledger replay calls,',sum(x['checked']for x in pools),'readback bytes')
if __name__=='__main__':verify()
