"""Audit the *visible* attempt and numeric runtime counters independently."""
from design import *
import time
def clean_hash(s):
    s=re.sub(r'run-.{8}\\\\chats\\\\conversation-[a-f0-9]{64}','<active>',s)
    return sha(s.encode())
def numeric(receipt):
    usage=[json.loads(line) for line in (TOOLS.parent/'state/usage.json').read_text(encoding='utf8').splitlines() if line.strip()]
    start=receipt['submitted'];end=start+receipt['wall_s']
    matched=[];by_call=[]
    for c in receipt['calls']:
        st=c['at']
        until=c.get('at_end',end)
        u=c.get('usage',{})
        options=[(i,m) for i,m in enumerate(usage) if st-1.1<=m['at']<=until+1.1 and m['model']=='qwen4-local'
             and ((u and (m['prompt_tokens'],m['completion_tokens'])==(u.get('prompt_tokens'),u.get('completion_tokens')))
             or (not u and m['finish']=='cut' and not receipt['completed']))]
        if len(options)>1:
            # Repeated classifier requests can share both token counts, but the
            # second start must leave time for its recorded computation.
            options=[(i,v) for i,v in options if v['at']+(v['decode_ms']+v['prefill_ms'])/1000<=until+.1]
        assert len(options)==1,(receipt['id'],c['sent_s'],len(options))
        idx,v=options[0]
        assert idx not in matched
        matched.append(idx)
        if c.get('engine'):assert all(v[k]==n for k,n in c['engine'].items())
        by_call.append({**{k:v[k] for k in ('prompt_tokens','cached_tokens','completion_tokens','decode_ms','prefill_ms','finish')},
            'sent_s':c['sent_s'],'end_s':c.get('end_s'),'effort':c.get('effort'),'first_visible_delta_s':c.get('text_at_s'),
            'first_tool_delta_s':c.get('call_at_s'),'provenance':'matched by time and token counts' if u else 'unique cut in request interval'})
    collisions=[i for i,m in enumerate(usage) if start-1<=m['at']<end and i not in matched]
    return by_call, len(collisions)

def evaluate(r):
    trial=r['trial'];code=r['id'];domain=trial['family'];arm=trial['reader']
    assert trial==load(DEST/'protocol.json')['trials'][int(code[1:])-1]
    assert all(c['effort']=='xhigh' for c in r['calls'] if c['full_catalog'])
    assert r['runtime']==RUNTIME.name
    initial=load(HERE/'captures'/code/'input-01.json')
    assert sha(json.dumps(initial,ensure_ascii=False,separators=(',',':')).encode())==r['calls'][0]['payload_hash']
    assert initial['messages'][-1]['content'][-1]['text']==trial['prompt']
    assert initial['model']=='qwen4-local' and initial['reasoning_effort']=='xhigh' and initial['temperature']==0 and initial['seed']==131412
    raw=json.dumps(initial,ensure_ascii=False)
    first_hash=clean_hash(raw)
    calls=[e for e in r['trace'] if e['event']=='call']
    responses={e.get('id'):e.get('value',{}).get('output') for e in r['trace'] if e['event']=='tool'}
    evidence=[]
    for c in calls:
        x={'name':c['name'].split('__')[-1],'at_s':c['observed_s'],'args':c['args'],'id':c.get('id')}
        ret=responses.get(c.get('id'))
        if x['name'] in ('search_sources','read_source') and ret:
            try:obj=json.loads(ret)
            except (ValueError,TypeError):obj=None
            if obj is not None:
                check=Archive(domain,arm).dispatch(x['name'],x['args'])
                assert obj==check,(code,c['id'],'Replay mismatch')
                x['verified_source_return']=True
                x['return']=obj
            else:x['error']=str(ret)[:200]
        elif ret:x['output']=str(ret)[:800]
        evidence.append(x)
    by_call,collisions=numeric(r)
    result={'id':code,'family':domain,'reader':arm,'state':trial['state'],'runtime':r['runtime'],'session':r['session'],
        'normalized_initial_sha256':first_hash,'initial_tool_schema_sha256':r['calls'][0]['tool_schema_hash'],
        'initial_payload_sha256':r['calls'][0]['payload_hash'],'prompt_sha256':trial['prompt_sha256'],'receipt_sha256':sha((HERE/'receipts'/(code+'.json')).read_bytes()),
        'wall_s':r['wall_s'],'state_native':r['native_state'],'completed':r['completed'],'asked':r['question'],'changed':r['changed_files'],
        'game_seen':r['game_seen'],'other_engine_records':collisions,'requests':by_call,'tool_count':len(calls),'tools':evidence,
        'source_opens':sum(e['name']=='read_source' for e in evidence),'first_tool_s':next((x['at_s'] for x in evidence),None),
        'tool_ms_sum':sum(x.get('duration_ms',0) for x in r['ui'] if x['event.name']=='qwen-code.tool_call'),
        'first_answer_event_s':next((e['observed_s'] for e in r['trace'] if e['event']=='answer'),None),
        'last_answer_start_s':next((c.get('first_visible_delta_s') for c in reversed(by_call) if c.get('first_visible_delta_s')),None) if r['completed'] else None,
        'final':r['final'],'generated':sum(v['completion_tokens'] for v in by_call),
        'input_noncached':sum(v['prompt_tokens']-v['cached_tokens'] for v in by_call),
        'prefill_s':round(sum(v['prefill_ms'] for v in by_call)/1000,3),'decode_s':round(sum(v['decode_ms'] for v in by_call)/1000,3)}
    return json.loads(json.dumps(result,ensure_ascii=False).replace(json.dumps(str(Path.home()))[1:-1],'<home>'))

def all_done():
    data=[evaluate(load(p)) for p in sorted((HERE/'receipts').glob('s??.json'))]
    assert len({r['session'] for r in data})==len(data)
    for i in range(0,len(data)-1,2):
        a,b=data[i:i+2]
        assert a['normalized_initial_sha256']==b['normalized_initial_sha256'],('inspect mismatched input',a['id'],b['id'])
    return data
if __name__=='__main__':
    rows=all_done()
    for r in rows:
        print(r['id'],r['state_native'],r['wall_s'],r['generated'],r['source_opens'],r['other_engine_records'],r['first_tool_s'],r['final'][:110])
    if len(rows)==10:save(DEST/'trials.json',rows)
