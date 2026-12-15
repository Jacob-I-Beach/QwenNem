"""Trial shim for the actual isolated Qwen Code Desktop session server. No daily config edits."""
from projects import *
from guide import MANUAL
from selector import get_plan,choose,grammar
import sys,threading,time,os,shutil,re
sys.path.insert(0,str(HERE.parent/'sv3'))
import native as n
import routes
sys.path.insert(0,str(HERE))
import evaluate
n.HERE=HERE
n.JOBS=JOBS
LEDGER=ROOT/'outputs/Qwen4-local/state/usage.json'
start_at=None
def ledger():
    # Read only numeric usage rows added during this run.
    global start_at
    if start_at is None:start_at=LEDGER.stat().st_size
    with LEDGER.open('rb') as f:
        f.seek(start_at)
        return [json.loads(l)for l in f.read().splitlines(keepends=True)if l.strip()and l.endswith(b'\n')]
n.read_ledger=ledger
def response_gate(q,g):
    """Both typed arms leave the tools open after explicit provider errors, even if the raw text resembles a result."""
    kind,reason=choose(g.plan,q['messages'])
    if kind!='open' and g.plan.file:
        last=next((m for m in reversed(q['messages'])if m.get('role')=='tool'),{})
        result=n.compact(last.get('content'))
        if re.search(r'(?i)duplicate provider|ignored and not executed|failed to|could not|was denied|cannot (?:read|open)|permission|api.error|no such|error|does not exist|tool call.{0,15}failed',result):
            return 'open','tool response contained an error'
    return kind,reason
def dispatch(g,q):
    assert q['model']=='qwen4-local'
    tools=[x['function']['name']for x in q.get('tools',[])if 'function'in x]
    if 'mcp__local_workbench__read_source' not in tools:return n.generate(g,q,'auxiliary')[0]
    if q.get('reasoning_effort')=='none' and '[SUGGESTION MODE:' in str(q['messages'][-1]):
        g.flags['suggestions_suppressed']=True
        return b''.join(n.cassette(''))
    assert q.get('stream')and q.get('reasoning_effort')=='xhigh'
    start=time.perf_counter()
    if 'plan' not in g.flags:
        if g.arm=='S':plan=get_plan(g.case['prompt'])
        elif g.arm=='M':plan=MANUAL[g.key]
        else:
            from selector import Contract
            plan=Contract(why='control')
        g.plan=plan
        g.flags.update(plan=plan.record(),decisions=[])
    decision,reason=response_gate(q,g)
    if decision!='open':
        assert 'response_format' not in q and not q.get('grammar')
        q.update(grammar=grammar(decision))
    dt=time.perf_counter()-start
    q.update(seed=731824,temperature=0,thinking_budget=896,max_tokens=1536,stream_options={'include_usage':True})
    q.setdefault('chat_template_kwargs',{})['enable_thinking']=True
    event=dict(shape=decision,reason=reason,selector_s=round(dt,7),instructions=digest(g.case['prompt'].encode()),
      schemas=digest(enc(tools)),prior_tool_responses=sum(x.get('role')=='tool' for x in q['messages']))
    g.flags['decisions'].append(event)
    data,text,action,finish=n.generate(g,q,'ordinary')
    event.update(action=action,finish=finish,answer_hash=digest(text.encode()))
    return data
def scripted(g,q,phase,names):
    if 'respond_in_schema'in names:return routes.demo(g,q,phase,names)
    if g.key=='15':
        hist=[m for m in q['messages']if m.get('role')=='tool']
        path=str(g.mock_folder/'market.ini')
        if not hist:return n.cassette(tool=('read_file',{'file_path':path}))
        if len(hist)==1:return n.cassette(tool=('edit',{'file_path':path,'old_string':'[produce]\ndelay=18','new_string':'[produce]\ndelay=26'}))
        if len(hist)==2:
            chunks=n.cassette(tool=('read_file',{'file_path':path}))
            if getattr(g,'duplicate',False):return chunks
            return [c.replace(b'demo_9',b'demo_second_read')for c in chunks]
        return n.cassette('26 | 18')
    if g.key=='13':
        if not any(m.get('role')=='tool'for m in q['messages']):return n.cassette(tool=('read_file',{'file_path':str(g.mock_folder/'routes.csv')}))
        return n.cassette('18 | 11')
    return n.cassette('24 | 39')
n.decide=dispatch
n.demo=scripted
def check_resources():
    if (HERE/'pause').exists():raise RuntimeError('Pause requested')
    if n.game():raise RuntimeError('Game detected. Paused.')
    if shutil.disk_usage('C:/').free<800*1024*1024:raise RuntimeError('Low disk')
    for _ in range(60):
        if n.idle():return
        time.sleep(1.)
    raise RuntimeError('Other model use')
def freeze():
    evaluate.validate()
    ids=study_order()
    baseline=ROOT/'outputs/Qwen4-local'
    runtime=n.RUNTIME
    files=[HERE/x for x in ('projects.py','common.py','evaluate.py','desktop.py','guide.py','selector.py','archive.py','classify.py','check_selector.py')]
    files+=[HERE.parent/nm for nm in ['sv3/native.py','sv1/scope.py','qwen4-tool-catalog/native_test.py','qwen4-tool-catalog/test_scope.py']]
    build=baseline/'runtime/rustingstrata.exe'
    assert sha(build)==read(ROOT/'outputs/Qwen4-reasoning-width/protocol.json')['stock']
    doc=dict(selector_lock=first_lock(),version='1.0',projects=JOBS,manual={k:v.record()for k,v in MANUAL.items()},
       source={p.relative_to(ROOT).as_posix():sha(p)for p in files},backend=sha(build),desktop_build=runtime.name,
       agent=sha(runtime/'lib/cli-entry.js'),profile_prompt=sha(n.nt.BASE/'QWEN.md'),order=ids,
       workload='Eighteen synthetic jobs. Eleven have explicit or implicit field requirements. Seven use ordinary language, including private decisions and missing facts. Three isolated native sessions per task, each with a fresh profile and files. All six permutations three times. No user media, stored chats, public web or paid services.',
       primary='Completed, accurate handoff by 90 seconds with no unauthorized changes and a supporting read where required. For grocery display verify the new values via readback after a real edit. Keep format, evidence, clarification, and file outcomes separately. A pending question can pass a designated missing-input task. Predefined text tests for prose require manual sensitivity review. Compare the same projects by matched gains, losses and true latency. Primary result includes failures and timeouts.',
       timing='From submission through native result or question, excluding isolated daemon startup. Measure with the active stock service including cache reuse and speculative decoding when applicable. No resetting daily caches. Same greedy settings, Extra High requested with 896 reasoning and 1536 total tokens per foreground call for all arms. A native tool session can make multiple calls. Cache and profile IDs can change. Probe post-turn suggestions are suppressed. Execution uses local tools in disposable project folders.',
       arms='A ordinary, S automatic CPU, M supplied contract by investigator. S uses only the current user message and actual matched tool results. M gets a requested reply type and tool precondition, no answer. Both use the same final grammar compiler and evidence gate. A no-op selector leaves all channels available. No extra calls for these selectors. Record harmful forcing, missed constraints and unnecessary interventions. Score first-pass results without retrospective fixes.',
       probe='Separate direct local classification, name a type from the same menu plus N, R or W for whether a prerequisite exists. Count exact matches, skipped cases, false constraints and wall time independently. No grades from classification responses count toward the delivered-task total. Probe after the main trials.',
       limits='No deployment or training decision from this single screen. Grammatical decoding can change the sampler and speculative execution. Include ordinary and already-correct jobs. Interleaved real user work invalidates timing. Keep every started receipt and reschedule only infrastructure failures with a separate ledger.')
    p=OUT/'protocol.json'
    if not p.exists():save(p,dict(doc,created=utc()))
    else:
        v=read(p);v.pop('created')
        assert v==doc
    return sha(p)
def launch(live,ids):
    if live:
        print('Lock',freeze(),flush=True)
        check_resources()
    for f in ('smoke','receipts'):(HERE/f).mkdir(exist_ok=True)
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway) as g:
        g.live=live;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for ident in ids:
                if live:
                    if (HERE/'receipts'/(ident+'.json')).exists():continue
                    check_resources()
                if not live and ident=='15S':
                    g.duplicate=True
                    n.run_one(g,ident)
                    stale=read(HERE/'smoke/15S.json')
                    save(HERE/'smoke/duplicate.json',stale)
                    assert not evaluate.grade(stale)['evidence']
                    assert stale['flags']['decisions'][-1]['shape']=='open',stale['flags']['decisions']
                    g.duplicate=False
                n.run_one(g,ident)
                result=read(HERE/('receipts' if live else 'smoke')/(ident+'.json'))
                val=evaluate.grade(result)
                if live:assert result['id']==ident
                choices=[x['shape'] for x in result['flags']['decisions']]
                n.log('Receipt',ident,choices,'grade',val['success'],'errors',result['errors'])
                assert not result['errors']
                if live:
                    assert len(result['calls'])==result['engine_events_in_interval'] and not result['game_seen']
                else:
                    print('Scripted observation',val,choices,flush=True)
                    assert val['success'] and choices[-1]=='pipe2' and set(choices[:-1])<=set(['open'])
        finally:g.shutdown();th.join(4)
    n.log('Done with native trials' if live else 'Offline fixture test done')
if __name__=='__main__':
    if sys.argv[1]=='smoke':launch(False,['13S','15S','02M'])
    if sys.argv[1]=='freeze':print(freeze())
    if sys.argv[1]=='live':launch(True,study_order())
