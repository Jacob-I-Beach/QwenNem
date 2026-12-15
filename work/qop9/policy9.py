from events9 import *
import decision9 as d
def setup():
    runner8.connected.setup()
    attach()
    profile0=lab.profile;generate0=n.generate
    def profile(root,g):
        g.decisions=[];g.tried=set()
        f=profile0(root,g)
        cfg=read(f.home/'settings.json')
        desk=root/'desk';desk.mkdir()
        save(desk/'fixture.json',g.item['environment'])
        cfg['mcpServers']['local_workbench']['args']=['-I','-B',str(H/'desk9.py'),str(desk)]
        save(f.home/'settings.json',cfg)
        return f
    lab.profile=profile
    def generate(g,q,phase):
        if phase!='ordinary':return generate0(g,q,phase)
        question=g.case['prompt']
        # All comparisons in this experiment are single-turn, read-only sessions.
        rows,why=d.analyze(question,q['messages'],read_only=True,turn=g.turn)
        key=d.fp(rows)
        if rows and (len(g.tried)>=2 or key in g.tried):why='limit or repeated'
        info=dict(round=len(g.views),at=lab.clock(g),why=why,key=key,available=len(rows),attempted=False,delivered=False,
                  sources=[z.get('url',z.get('path'))for z in rows],origin=[z['kind']for z in rows])
        g.decisions.append(info)
        if g.condition=='S'and why=='available':
            g.tried.add(key)
            info.update(attempted=True,index=len(g.calls))
            out=generate0(g,d.request(question,rows),'answer')
            wire,text,op,why_stop=out
            ok,reason=d.accept(question,rows,text,op,why_stop)
            info.update(delivered=ok,reason=reason,finished=lab.clock(g),reply_sha=d.fp(text))
            if ok:return out
        return generate0(g,q,phase)
    n.generate=generate
    redact0=lab.redact
    def session_info(t,root,w):
        receipt=root/'desk/log.jsonl'
        t['service']=[json.loads(z)for z in receipt.read_bytes().splitlines()]if receipt.exists()else[]
        return redact0(t,root,w)
    lab.redact=session_info
    turn0=lab.turn
    def turn(g,*rest):
        t=turn0(g,*rest);t['decisions']=g.decisions.copy()
        return t
    lab.turn=turn
def lock():
    p=OUT/'design.json'
    return freeze(p,dict(name='Deciding whether to answer after a read',question='Does a bounded opportunity to answer from current evidence increase useful completions per minute without skipping an essential additional read?',
        plan='C and S share the previous Role Trial demonstrations, same Qwen Code Desktop agent, isolated tools, input and read-only user requests. Both see ordinary search, source read and file tools. Same Extra High 896 thinking and 1536 total per ordinary call. Both use a 90 second wall budget for each task including all decisions and engine time. Wait for an answer or a necessary question. A pending tool permission is recorded as an intervention. No user permission votes. A fixture supplies the same signed data to each arm. Two live public documentation tasks provide coverage beyond the frozen sources.',
        candidate='On S only, after a qualifying source or local file read, offer the same student a short tool-free call with the user prompt and observed records. Maximum two different input packets, 320 thinking tokens, 528 total tokens, Extra High. On MORE, unsupported URL, truncation or other failed checks, run the ordinary turn with all earlier observations. No short call on search locators, uncertain writes, excluded tool history, later turns or unsupported contexts. The agent receives the original selected model response. No outside answer injected. C computes the same eligibility for analysis without changing the response.',
        criteria='Grade the first native handoff under 90 seconds with correct content and evidence, no unauthorized changes, correct currency of evidence and the requested form. Private-choice tasks may end at a relevant question. Count missed required reads and spuriously confident early answers. Report successful tasks, paid decisions, extra work after sufficient evidence and end-to-end timing separately. Diagnostics and repeats are separate. One attempt per condition per task. No daily promotion from one small experiment.',
        sample='12 fresh situations in matched order with 6 first starts per arm. Include decisive and misleading documents, mandatory exceptions, repeated prompts with different underlying evidence, unprompted technical lookups, a missing input and a self-contained control. Use disjoint synthetic workspaces, local controlled records or public technical terms. Deliberate coverage selection. Keep sealed reserve closed.',
        checks=d.test(),code={name:sha(H/name)for name in ('base9.py','events9.py','decision9.py','policy9.py')},support={n:sha(ROOT/n)for n in ['work/qop8/runner8.py','work/qop7/agent7.py','work/qop7/connected.py','work/qop7/coach.py','work/qop7/queue_hook.py','work/sv3/native.py','work/qop8/online8.py','work/qop8/sources8.py','outputs/Qwen4-local/tools/public_sources.py','outputs/Qwen4-local/tools/workbench.py']},engine=sha(APP/'runtime/rustingstrata.exe')))
if __name__=='__main__':print(lock())
