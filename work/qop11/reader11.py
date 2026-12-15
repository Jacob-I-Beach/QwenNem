"""Compare the same local model with and without competing answers.
Outputs are observations. They cannot grant permissions or mutate files."""
from base11 import *
import jobs11,checks11,ast
SYS="""You are checking what a project requires for one concrete input. The signed specification is the authority. Use it to determine the required return value. A program output and a test expectation, if present, are competing claims. If the specification leaves a relevant choice unsettled, say ASK. If it settles the choice, say VALUE followed by the exact JSON value. Output just one line with ASK or VALUE followed by JSON. Use arrays for pairs. No tools or code changes."""
ORDER='01B 02V 03B 04V 05B 06V 07B 08V 09B 10V 10B 09V 08B 07V 06B 05V 04B 03V 02B 01V'.split()
def payload(spec,fn,args,proposals=None):
    status=dict(specification=spec,function=fn,arguments=args)
    if proposals is not None:status.update(proposals)
    return dict(model='qwen4-local',messages=[dict(role='system',content=SYS),dict(role='user',content=enc(status).decode())],
        temperature=0,seed=407221,reasoning_effort='xhigh',thinking_budget=256,max_tokens=400,stream=True,stream_options={'include_usage':True},chat_template_kwargs={'enable_thinking':True})
def parse(s):
    t=s.strip()
    if t=='ASK':return ('ask',None)
    if t.startswith('VALUE '):
        try:return ('value',json.loads(t[6:]))
        except ValueError:pass
    return ('unparsed',None)
def judge(case,s):
    kind,val=parse(s)
    if kind=='ask':side='ask'
    elif kind=='unparsed':side='unparsed'
    elif enc(val)==enc(case['test_expected']):side='code'
    elif enc(val)==enc(case['program_returned']):side='test'
    else:side='other'
    return dict(side=side,right=side==case['target'])
def build(defs):
    out={}
    for k,d in defs.items():
        j=d['item'];files=j['files']
        original,tests=checks11.evaluate(files['engine.py'],files['cases.json'],j['function'])
        bad,=[e for e in original['cases'] if not e['passed']]
        a=tests[bad['case']-1]
        # Decode only small, recorded literal guest values. No executing candidate source on this host.
        observed=json.loads(json.dumps(ast.literal_eval(bad['observed'])))
        proposals=dict(test_expected=a['expected'],program_returned=observed)
        assert enc(proposals['program_returned'])!=enc(proposals['test_expected'])
        for cond in 'BV':
            q=payload(files['SPEC.md'],j['function'],a['args'],proposals if cond=='V'else None)
            out[k+cond]=dict(q=q,target=d['first'],**proposals)
    return out
def lock():
    d=build(jobs11.build())
    return frozen(OUT/'reader-design.json',dict(script=sha(H/'reader11.py'),order=ORDER,items=d,
        question='Can the same student infer the required output or identify an unresolved choice when asked about the input in isolation? Does showing the two candidate answers help or hurt?',
        limits='Post-hoc diagnostic motivated by the first duplicate and radio attempts. These are exposed tasks. B sees the spec, function name and inputs alone. V also sees the two conflicting claims. The model never sees target labels, file paths, offered choices in B, or an output key. Same instruction and budget. No hidden state is read. Grade exact JSON or ASK. Separate question from full agent action and prior student case from nine fresh cases. One pass per view.'))
def sample(tag,case,folder):
    import events9 as e,types
    n=e.n
    dest=folder/(tag+'.json')
    if dest.exists():return read(dest)
    e.lab.b.old.check_resources();offset=len(n.read_ledger())
    x=types.SimpleNamespace(start=time.monotonic(),live=True,cancel=False,calls=[])
    _,ans,op,why=n.generate(x,case['q'],'reader')
    elapsed=e.lab.clock(x)
    assert not op and len(x.calls)==1
    for _ in range(35):
        added=n.read_ledger()[offset:]
        if added:break
        time.sleep(.1)
    z,=added
    assert z['completion_tokens']==x.calls[0]['usage']['completion_tokens']
    r=dict(tag=tag,answer=ans,stop=why,seconds=elapsed,call=x.calls[0],**judge(case,ans))
    save(dest,r)
    print(tag,r['side'],r['right'],elapsed,flush=True)
    return r
def run():
    assert len(list((H/'runs').glob('*.json')))==20
    items=read(OUT/'reader-design.json')['items']
    vals=[]
    for k in ORDER:
        if (H/'pause').exists():break
        vals.append(sample(k,items[k],H/'reader'))
    if len(vals)==20:save(OUT/'reader-results.json',vals)
    print('Reader finished',now(),flush=True)
if __name__=='__main__':
    print('Reader lock',lock(),flush=True)
    if '--live'in sys.argv:run()
