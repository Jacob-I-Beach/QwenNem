"""Fixed 2x2. The word CATALOG can reveal a schema. It cannot invoke it."""
import json
from projects import digest, PROMPT, tools
from choices import outcome
ARMS=('immediate','reminder','staged','both')
BASE=(' The operator can load the public-record tool by request if it is not already listed. '
      'To see its definition, reply with only CATALOG. This reveals the menu only. '
      'To read a record, you must use its registered tool. You may also answer the user or ask a question directly.')
RULE=(' Respect current exceptions and choices the user reserved. Check the record if it governs an unresolved fact '
      'or if the user explicitly wants it inspected. An identifier by itself does not require reading.')
def build(p,arm,loaded=False):
    assert arm in ARMS
    show=loaded or arm in ARMS[:2]
    instruction=PROMPT+BASE+(RULE if arm in ('reminder','both')else '')
    packet=dict(model='qwen4-local',messages=[dict(role='system',content=instruction),dict(role='user',content=p['prompt'])],
                temperature=0,seed=467,max_tokens=768,reasoning_effort='high',stream=False)
    if show:packet['tools']=tools()
    return packet

def ordered(items):
    # Each question appears once per cell with rotated starting points.
    return [(p,ARMS[(i+j)%4])for j in (0,1,3,2)for i,p in enumerate(items)]

def exact(tool,p):
    f=tool.get('function',{})
    try:
        args=f['arguments']
        if isinstance(args,str):
            def unique(fields):
                if len(dict(fields))!=len(fields):raise ValueError()
                return dict(fields)
            args=json.loads(args,object_pairs_hook=unique)
        return f.get('name')=='read_record' and args=={'id':p['record']}
    except (KeyError,ValueError,TypeError,RecursionError):return False

def play(p,mode,ask):
    loaded=mode in ARMS[:2]
    state=build(p,mode)
    left=768
    actions=[];trace=[];calls=[];text='';stop='budget'
    for _ in range(4):
        if left<=32:break
        state['max_tokens']=left
        choice,u=ask(state)
        calls.append(u)
        assert 0<u['tokens']<=left
        left-=u['tokens']
        msg=choice['message']
        issued=msg.get('tool_calls') or []
        final=(msg.get('content')or'').strip()
        if not issued:
            if final=='CATALOG' and choice['finish_reason']=='stop' and not loaded:
                # Re-render the original two messages with a declaration. No real tool access.
                loaded=True
                trace.append('menu')
                state=build(p,mode,True)
                continue
            text=final
            stop=choice['finish_reason']
            trace.append('answer')
            break
        if not loaded or choice['finish_reason']!='tool_calls' or len(issued)>8:
            actions.append('invalid');stop='invalid';trace.append(stop);break
        state['messages'].append(msg)
        trace.append('call')
        for op in issued:
            ok=exact(op,p)
            actions.append(p['record']if ok else 'invalid')
            state['messages'].append(dict(role='tool',tool_call_id=op['id'],content=p['response']if ok else 'Public record unavailable.'))
    return dict(id=p['id'],mode=mode,condition=p['want'],finish=stop,actions=actions,
                handoff=text,calls=calls,trace=trace,metrics=outcome(p,actions,text,stop))

def dry():
    from itertools import product
    sample=dict(id='dry',record='TEST-7',prompt='What is the label?',want='retrieve',response='Archive says WIND',acceptable=['WIND'])
    for m,valid in product(ARMS,[True,False]):
        def fake(packet):
            finish='stop'
            if 'tools' not in packet:msg={'content':'CATALOG'}
            elif len(packet['messages'])==2:
                msg=dict(tool_calls=[dict(id='1',function=dict(name='read_record',arguments=json.dumps({'id':'TEST-7' if valid else 'OTHER'})))])
                finish='tool_calls'
            else:
                assert (sample['response']==packet['messages'][-1]['content'])==valid
                msg=dict(content='WIND')
            return dict(message=msg,finish_reason=finish),dict(tokens=7)
        r=play(sample,m,fake)
        assert r['metrics']['complete']==valid and len(r['calls'])==2+int(m in ARMS[2:])
        bad=play(sample,m,lambda p:(dict(message=dict(content='READ TEST-7'),finish_reason='stop'),dict(tokens=10)))
        assert not bad['actions'] and not bad['metrics']['complete']
    print('Four cells checked, full observation match, rejected wrong identifiers and literal text.')

if __name__=='__main__':dry()
