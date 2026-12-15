"""Route terminal answers using only observable evidence. No evaluator reference keys."""
from fresh import *
import native as n
import gate,checker,re
def render(g,text,proof):
    g.flags['rendered']=True
    # A local, deterministic receipt. Only used on an independently certified candidate.
    return b''.join(n.cassette(proof['answer']))
def decide(g,q):
    assert q['model']=='qwen4-local'
    names=[t['function']['name'] for t in q.get('tools',[]) if 'function' in t]
    if 'mcp__local_workbench__read_source' not in names:return n.generate(g,q,'auxiliary')[0]
    if q.get('reasoning_effort')=='none' and '[SUGGESTION MODE:' in str(q['messages'][-1]):
        g.flags['post_turn_suggestions_suppressed']=True
        return b''.join(n.cassette(''))
    assert q.get('stream') and q.get('reasoning_effort')=='xhigh'
    seed=127403+int(g.key)
    q.update(seed=seed,stream_options={'include_usage':True})
    stage=g.arm!='A'
    if stage:
        q['reasoning_effort']='none'
        q['messages'][0]['content']+='\n\n'+n.ROUTE
    result,text,action,finish=n.generate(g,q,'collect' if stage else 'ordinary')
    if action or finish!='stop':return result
    prompt=g.case['prompt']
    raw=[m.get('content') for m in q['messages'] if m['role']=='tool']
    body=prompt+'\n\nObservations from the active session\n'+n.compact(raw)
    g.flags.update(draft=text,draft_s=n.clock(g))
    if g.arm=='A':return result
    if g.arm=='F':
        if text.strip(' .!*"')=='READY_FOR_ANSWER':
            g.flags['handoff']=True
            result,text,action,finish=n.generate(g,n.onepass(n.FINAL,body,'xhigh',seed),'finish')
        if action or finish!='stop':return result
        texts=[prompt]+list(checker.strings(raw))
        proof=checker.check(texts,text);g.flags['verification']=proof
        if proof['status']=='violation' and n.clock(g)<80:
            packet=body+'\n\nDraft\n'+text+'\n\nSubstitution tests\n'+n.compact(proof)
            wire,alt,action,reason=n.generate(g,n.onepass(n.FIX,packet,'none',seed),'revise')
            second=checker.check(texts,alt)
            g.flags.update(revision=alt,second=second,accepted=False)
            if not action and reason=='stop' and second['status']=='consistent':
                result=wire;g.flags['accepted']=True
        return result
    source=gate.record(prompt,q['messages'])
    decision=gate.choose(prompt,text,source)
    g.flags.update(evidence_complete=bool(source),route=decision)
    if source:g.flags['verification']=gate.validate(source,text)
    if g.arm=='S':
        if decision=='verified':return render(g,text,g.flags['verification'])
        if decision=='direct':return result
    assert g.arm in ('S','H')
    g.flags['handoff']=True
    final,alt,action,reason=n.generate(g,n.onepass(n.FINAL,body,'xhigh',seed),'finish')
    g.flags['later_draft']=alt
    if not action and reason=='stop' and source:
        proof=gate.validate(source,alt)
        g.flags['second']=proof
        if proof['status']=='supported':return render(g,alt,proof)
        # An uncertified candidate must remain distinguishable from a verified receipt.
    return final

def demo(g,q,phase,tools):
    assert not g.live
    if 'respond_in_schema' in tools:
        return [n.compact({'model':'qwen4-local','choices':[{'index':0,'message':{'role':'assistant','tool_calls':[{'id':'schema','type':'function','function':{'name':'respond_in_schema','arguments':'{"shouldBlock":false}'}}]},'finish_reason':'tool_calls'}]}).encode()]
    if phase=='finish':return n.cassette('Max 6 | no\nThe cap is binding.')
    if phase=='revise':return n.cassette('Max 6 | no\nThe cap is binding.')
    history=[m for m in q['messages'] if m['role']=='tool']
    if g.key=='04' and not history:return n.cassette(tool=('read_file',{'file_path':str(g.mock_folder/'quote.csv')}))
    if g.key=='11':
        if not history:return n.cassette(tool=('read_file',{'file_path':str(g.mock_folder/'gallery.ini')}))
        if len(history)==1:return n.cassette(tool=('edit',{'file_path':str(g.mock_folder/'gallery.ini'),'old_string':'step=2','new_string':'step=7'}))
        if len(history)==2:return n.cassette(tool=('read_file',{'file_path':str(g.mock_folder/'gallery.ini')}))
        return n.cassette('Fixture edited.')
    if g.key=='09':
        if not history:return n.cassette(tool=('mcp__local_workbench__read_source',{'url':'https://desk.example.test/tours/notice','focus':'tour notice'}))
        return n.cassette('Archive received' if 'F-70' in str(history) else 'Error')
    if g.key=='01':return n.cassette('Max 6 | no\nActually Max 8 | yes. I reversed the result.')
    return n.cassette('Max 9 | yes')
n.demo=demo;n.decide=decide
