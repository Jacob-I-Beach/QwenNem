from stock12 import *
import statistics
LONG='Give the single line of positive integers 1 through 500 separated by commas and spaces. Do not skip a number or use ellipses. Begin with 1.'
FOCUS='Answer in one sentence. What was the code for the bridge survey, and which site signed it?'
DEF='Original CUDA release. Controlled runs use 512 fixed expert slots where feasible and the released adaptive defaults otherwise only in the separate reference configuration. KV q8, 135168 positions, 8 CPU threads, MTP 1, text only, zero parked-slot RAM, same weights. A token cap can cut response text. Score the three requested code strings and bridge recall only. Measure a timing slice of a long counting response separately. No training or app promotion.'
PLANS={
 'adaptive':dict(fixed=False,chunk=2048),
 'matched':dict(chunk=2048),
 'trace':dict(trace=True,chunk=2048),
 'wide':dict(chunk=4096),
 'stages':dict(sync=True,chunk=2048),
 'floating':dict(mode='floating',chunk=2048),
 'tracefloat':dict(mode='floating',chunk=2048,trace=True),
 'small':dict(chunk=1024)}
def lock():
    return freeze(OUT/'backend-design.json',dict(created_by='Stock RTX 4060 study',source={n:sha(H/n)for n in ('stock12.py','telemetry12.py','gpu_trace.cpp','bench12.py')},runtime=sha(EXE),plugin=sha(H/'gpu_trace.dll'),packages=read(H/'sdk/verified.json'),protocol=DEF,plans=PLANS,
      goal='Identify the limiting work and test a reversible software change. Preflight tracing on a cold 4096-token one-output call, plus a separate generation interval, then use the stock release without instrumentation. Measure cache reuse using a genuine follow-up after each completed cold request. Trace 32K if feasible. Fresh input means no reused prompt cache, not a cold disk. Keep adaptive serving separate from fixed placement.',
      comparisons='Adaptive baseline at 4K, 32K, 128K. Fixed-placement reference vs 4096-token chunk, prompted token counts 4096 and 32768. Repeat shorter inputs, log order, count preserved recall and wall time. Control Tensor Core relevance with the engine’s compatible floating route instead of eligible integer prefill kernels. Restrict floating, synchronized and 1024-chunk diagnostics to short requests unless a comparison justifies extending. Keep changes in temporary processes. Count profiler overhead, kernel interval unions, copy activity and overlap separately. No hardware unlock.',
      limits='Single machine and mostly a single synthetic document family, distinct lengths. Variable residency and timings. CUPTI intervals are not hardware performance counters. Explicit copies exclude unobserved CPU and memory activity. Do not claim kernel speed equals end-to-end speed. No extrapolation of accuracy from a timing probe.'))
def diff(a,b,k):
    if not(a.get(k)and b.get(k)):return None
    return [v-u for u,v in zip(a[k],b[k])]
def query(z,tag,messages,cap,reset=True,index=1,mark=False):
    idle();folder=z['folder'];call=z['call']
    if reset:call('/slots/0?action=erase',{},timeout=45)
    stats0=call('/api/stats');assert not stats0['busy']
    q=reply(messages,cap)
    data=enc(q);timings={};usage={};out=[];first=None;reason=None;marks={}
    print('Request',folder.name,tag,now(),flush=True)
    if z['trace']:marks['start']=action(folder,index,1)
    with tm.Samples(z['sensor'],z['pid'])as monitor,requests.Session()as session:
        session.trust_env=False
        start=time.monotonic()
        with session.post(z['url']+'/v1/chat/completions',data=data,headers={'Authorization':'Bearer '+z['key'],'Content-Type':'application/json'},stream=True,timeout=(5,850))as response:
            response.raise_for_status()
            for line in response.iter_lines(chunk_size=1):
                if not line.startswith(b'data:'):continue
                raw=line[5:].strip()
                if raw==b'[DONE]':break
                packet=json.loads(raw)
                if 'error'in packet:raise ValueError(str(packet['error'])[:180])
                timings.update(packet.get('timings')or{});usage.update(packet.get('usage')or{})
                for a in packet.get('choices',[]):
                    x=a.get('delta')or{};v=x.get('content')or''
                    if v.strip()and first is None:
                        first=round(time.monotonic()-start,6)
                        if mark and z['trace']:marks['generation']=action(folder,index,3)
                    if v:out.append(v)
                    if a.get('finish_reason'):reason=a.get('finish_reason')
        elapsed=time.monotonic()-start
    if z['trace']:marks['end']=action(folder,index,2,45)
    stats1=call('/api/stats')
    assert stats1['requests']==stats0['requests']+1 and usage['completion_tokens']>0
    answer=''.join(out)
    if reset:assert not timings.get('cache_n')
    assert usage['completion_tokens']==timings['predicted_n']
    lookup=diff(stats0,stats1,'experts');drafts=diff(stats0,stats1,'drafts')
    tokens=timings['prompt_n'];output=timings['predicted_n']
    sample=monitor.rows
    v=dict(tag=tag,start_utc=now(),payload=digest(data),model=z['config']['engine'],config={k:v for k,v in z['config'].items()if k not in ('adjustments','start_s')},reset=reset,index=index,
      prompt_tokens=usage['prompt_tokens'],cache=timings.get('cache_n',0),input_count=tokens,output_count=output,prefill_s=timings['prompt_ms']/1000,decode_s=timings['predicted_ms']/1000,
      input_rate=timings['prompt_per_second'],output_rate=timings['predicted_per_second'],first_text=first,wall=round(elapsed,6),stop=reason,
      answers_found=[x for x in doc.ANSWERS if x in answer],recall=all(x in answer for x in doc.ANSWERS),bridge='TULIP-528'in answer and 'linden ridge'in answer.lower(),
      experts=lookup,drafts=drafts,expert_resident_pct=round(lookup[0]*100/sum(lookup),3) if lookup and sum(lookup)else None,
      reply_sha=digest(answer.encode()),answer=answer,vram_bytes=stats1.get('vram'),sensor=tm.summary(sample),marks=marks)
    v['decode_sample']=tm.summary([r for r in sample if first is not None and r['s']>=first+.1])
    v['prefill_sample']=tm.summary([r for r in sample if first is not None and r['s']<first-.1])
    save(folder/(tag+'-samples.json'),sample);save(folder/(tag+'.json'),v)
    print('Result',folder.name,tag,'input',v['input_count'],'cached',v['cache'],'out',output,'t/s',round(v['input_rate'],1),round(v['output_rate'],2),'TTFT',v['first_text'],'recall',v['answers_found'],'GPU slots hits',v['expert_resident_pct'],'trace',marks.get('end'),flush=True)
    return v
def runset(z,docs,plan):
    counter=0
    def simple(tag,text,cap):
        nonlocal counter
        counter+=1
        return query(z,tag,[dict(role='user',content=text)],cap,index=counter,mark=tag.startswith('generate'))
    simple('primer','Write the names of all days of the week in order. Output nothing else.',12)
    def single(size,i=1,probe=False):
        nonlocal counter
        counter+=1;messages=full(docs[size])
        label=('one'if probe else'cold')+str(size)+'-'+str(i)
        v=query(z,label,messages,1 if probe else 160,index=counter)
        assert v['prompt_tokens']==size and v['input_count']==size
        if not probe:
            counter+=1
            w=query(z,'warm'+str(size)+'-'+str(i),messages+[dict(role='assistant',content=v['answer']),dict(role='user',content=FOCUS)],50,reset=False,index=counter)
            assert w['cache']>0
        return v
    if plan=='adaptive':
        single(4096);single(32768);single(131072)
        simple('generate1',LONG,256)
    elif plan in ('matched','wide'):
        single(4096,1,True)
        single(4096,1);simple('generate1',LONG,256)
        single(32768,1);single(4096,2);simple('generate2',LONG,256)
    elif plan=='trace':
        single(4096,1,True)
        simple('generate1',LONG,256)
        single(32768,1,True)
    elif plan=='tracefloat':
        single(4096,1,True)
    elif plan in ('stages','floating','small'):
        single(4096,1,True)
        if plan!='stages':single(4096,1);simple('generate1',LONG,256);single(4096,2)
    else:raise ValueError(plan)
def launch(state,plan):
    print('Start',plan,now(),flush=True)
    with instance(state/plan,**PLANS[plan])as z:
        if (OUT/'input-control.json').exists():data=documents()
        else:data=prepare(z)
        runset(z,data,plan)
    save(state/plan/'completed.json',dict(mode=plan,at=now()))
if __name__=='__main__':
    print('Lock',lock())
    if len(sys.argv)>1:
        name=sys.argv[1];assert re.fullmatch('[a-z0-9-]+',name)
        with reserve(name)as path:
            for item in sys.argv[2:]:launch(path,item)
