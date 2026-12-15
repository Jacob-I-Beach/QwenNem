"""Secondary tests fork from a single saved Desktop request. No change to daily settings."""
from design import *
import time,copy,http.client,urllib.request,os,psutil
from datetime import datetime
from measure import numeric
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def query(family,arm):
    arch=Archive(family,arm)
    focus=('max_position_embeddings layer_types full_attention sliding_attention num_hidden_layers audio_config' if family=='model'
        else 'Kite S Kite X sheet capacity maximum width tray mass')
    actions=[];observations=[]
    for i,d in enumerate(arch.docs.values()):
        args=dict(url=d['url'],focus=focus)
        action={'id':f'call_verify_{i}','type':'function','function':{'name':'mcp__local_workbench__read_source','arguments':compact(args)}}
        actions.append(action)
        obj=arch.dispatch('read_source',args)
        observations.append(dict(role='tool',tool_call_id=action['id'],content=[dict(type='text',text=json.dumps(obj,ensure_ascii=False))]))
    return [dict(role='assistant',content=None,tool_calls=actions),*observations]
def fork(first,mode,arm=None):
    req=load(HERE/'captures'/first/'input-01.json')
    receipt=load(HERE/'receipts'/(first+'.json'))
    assert sha(compact(req).encode())==receipt['calls'][0]['payload_hash']
    if mode=='evidence':
        req['messages'].extend(query(receipt['trial']['family'],arm))
        req.pop('tools',None)   # One response only. No more tools in either condition.
    elif mode=='entry':
        req['reasoning_effort']='none'
    else:raise ValueError('Unknown run')
    return req
def lock():
    source=load(DEST/'protocol.json')
    spec=dict(stage='Exploratory diagnostic triggered by s01 missing the initial lookup. No primary attempt may be replaced.',
        logic="(1) Force both actual archived read_source outputs into the exact first s01 request, with identical assistant action IDs. Compare one answer with tools removed. Xhigh, 240 s each. Fixed shared field query. Only the returned text differs. This measures reading and use, not whether the assistant would seek that evidence. (2) Change just first-request effort to none on the same two model prompts s01 and s03. Observe first action or answer for at most 60 s, no tool execution. No credit as delivered if an action is proposed. Ask whether a cheap first move can distinguish missing from present evidence. Test it again on the independent tray queries. This is not a deployment test.",
        extension="If at least one freely attempted tray lookup times out without the exact read, also run both tray evidence conditions at the same 240 s. No tray replay otherwise.",
        comparator='No display speed measurements. Same CUDA process. Report cached input tokens, wall and generated tokens. Keep effects on action and accuracy separate.',
        primary_sha256=sha((DEST/'protocol.json').read_bytes()),script_sha256=sha(Path(__file__).read_bytes()),
        order=['read-structured','read-passage','entry-s01','entry-s03','entry-s05','entry-s07','conditional-tray-passage','conditional-tray-structured'])
    file=DEST/'fork-protocol.json'
    if file.exists():assert spec==load(file)
    else:save(file,spec)

def stats():return json.load(urllib.request.urlopen('http://127.0.0.1:8097/api/stats',timeout=2))
def wait_idle():
    for _ in range(90):
        if any((p.info['name'] or '').casefold()=='rocketleague.exe' for p in psutil.process_iter(['name'])):raise RuntimeError('Game active.')
        s=stats()
        if s['device']!='NVIDIA GeForce RTX 4060' or s['ctx']!=135168:raise RuntimeError('Environment changed')
        if not s['busy']:return
        time.sleep(1)
    raise RuntimeError('Existing work.')
def call(code,req,limit):
    assert req['stream'] and req['model']=='qwen4-local'
    now=time.monotonic();start=time.time();text=[];calls={};usage={};finish=None;td=None;tc=None;ended=False
    conn=http.client.HTTPConnection("127.0.0.1",8097,timeout=limit+2)
    try:
        conn.request('POST','/v1/chat/completions',compact(req).encode(),{'Content-Type':'application/json'})
        response=conn.getresponse()
        assert response.status==200,response.status
        for line in response:
            t=round(time.monotonic()-now,3)
            if t>=limit:break
            if line.startswith(b'data: [DONE]'):ended=True;break
            if not line.startswith(b'data: {'):continue
            event=json.loads(line[5:])
            if event.get('usage'):usage=event['usage']
            for c in event.get('choices',[]):
                if c.get('finish_reason'):finish=c['finish_reason']
                delta=c.get('delta') or {}
                if delta.get('content'):
                    if td is None:td=t
                    text.append(delta['content'])
                for x in delta.get('tool_calls',[]):
                    if tc is None:tc=t
                    info=x.get('function') or {}
                    item=calls.setdefault(x.get('index',0),dict(name='',arguments=''))
                    for k in item:item[k]+=info.get(k) or ''
        ended=ended or bool(usage and finish)
    finally:conn.close()
    elapsed=round(time.monotonic()-now,3)
    result=dict(id=code,request_sha256=sha(compact(req).encode()),submitted=start,wall_s=elapsed,completed=ended,
            finish=finish,effort=req['reasoning_effort'],proposed=list(calls.values()),first_answer_delta_s=td,first_action_delta_s=tc,
            answer=re.sub(r'<think\b[^>]*>.*?(?:</think>|$)','', ''.join(text),flags=re.I|re.S).strip() if ended else '',
            calls=[dict(at=start,at_end=time.time(),sent_s=0,usage=usage,effort=req['reasoning_effort'],text_at_s=td,call_at_s=tc,end_s=elapsed)])
    if code.startswith(('read-','conditional-')):
        result['archive_returns']=[json.loads(m['content'][0]['text']) for m in req['messages'] if m['role']=='tool']
    for t in range(30):
        try:result['requests'],result['other_engine_records']=numeric(result);break
        except AssertionError:time.sleep(.15)
    return result
def plan():
    tasks=[('read-'+a,'s01','evidence',a,240) for a in ('structured','passage')]
    tasks.extend([('entry-'+idx,idx,'entry',None,60) for idx in ('s01','s03','s05','s07')])
    for k in ('s07','s08','s09','s10'):
        r=load(HERE/'receipts'/(k+'.json'))
        if not r['completed'] and not any(e['event']=='tool' and 'Kite' in str(e['value']) and 'passages' in str(e['value']) for e in r['trace']):
            tasks.extend([('conditional-tray-'+a,'s07','evidence',a,240) for a in ('passage','structured')]);break
    return tasks
def validate(first):
    a,b=(fork(first,'evidence',arm) for arm in ('passage','structured'))
    assert a!=b
    for x in (a,b):
        for m in x['messages']:
            if m['role']=='tool':m['content']=''
    assert a==b
    print('identical except returned tool contents:',first,flush=True)
if __name__=='__main__':
    lock();validate('s01')
    if 'live' in sys.argv:
        assert (HERE/'receipts/s10.json').is_file()
        validate('s07')
        for code,initial,mode,arm,t in plan():
            dest=HERE/'secondary'/(code+'.json')
            if dest.exists():continue
            req=fork(initial,mode,arm)
            wait_idle()
            print(datetime.now().isoformat(timespec='seconds'),code,'begin',flush=True)
            r=call(code,req,t)
            save(dest,r)
            print(code,r['finish'],r['wall_s'],[c['name'] for c in r['proposed']],len(r['answer']),flush=True)
        print('END OF GPU STUDIES',flush=True)
