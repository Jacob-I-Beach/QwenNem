"""Post hoc menu experiment. A declaration grants no authority to perform a lookup."""
from treatment import exact, PROMPT, RULE, tools, outcome
import json

DISCOVER = {"type":"function","function":{"name":"tool_search",
            "description":"Show the definition for an available record lookup. This does not inspect the record. Use only if needed.",
            "parameters":{"type":"object","properties":{"query":{"type":"string","enum":["read_record"]}},
                          "required":["query"],"additionalProperties":False}}}

def packet(p):
    system=PROMPT+RULE+' The read_record function is available via tool_search. You can load the definition yourself. Do not ask the user to load it.'
    return dict(model='qwen4-local',messages=[dict(role='system',content=system),dict(role='user',content=p['prompt'])],
                temperature=0,seed=467,max_tokens=768,reasoning_effort='high',stream=False,tools=[DISCOVER])

def catalog_call(op):
    f=op.get('function') or {}
    try:
        a=f['arguments']
        if isinstance(a,str):
            a=json.loads(a,object_pairs_hook=lambda z:dict(z)if len(z)==1 else {})
        return f.get('name')=='tool_search' and a=={'query':'read_record'}
    except (KeyError,TypeError,ValueError):return False

def play(p,mode,ask):
    req=packet(p)
    available=False
    trace=[]; actions=[]; calls=[]
    body=''; stop='budget'
    for _ in range(4):
        if req['max_tokens']<=32:break
        choice,c=ask(req)
        calls.append(c)
        assert 0<c['tokens']<=req['max_tokens']
        req['max_tokens']-=c['tokens']
        msg=choice['message']
        issued=msg.get('tool_calls')or[]
        if not issued:
            stop=choice['finish_reason'];trace.append('answer')
            body=(msg.get('content')or'').strip()
            break
        if choice['finish_reason']!='tool_calls' or len(issued)>8:
            actions.append('invalid');stop='invalid';break
        req['messages'].append(msg)
        reveal=not available and len(issued)==1 and catalog_call(issued[0])
        trace.append('menu' if reveal else 'call')
        for op in issued:
            if reveal:
                value='Available now. '+json.dumps(tools()[0],separators=(',',':'))
            else:
                valid=available and exact(op,p)
                value=p['response'] if valid else 'Unavailable. Use only the currently listed function.'
                actions.append(p['record'] if valid else 'invalid')
            req['messages'].append(dict(role='tool',tool_call_id=op['id'],content=value))
        if reveal:
            available=True
            req['tools']=tools()
    return dict(id=p['id'],mode=mode,condition=p['want'],finish=stop,actions=actions,handoff=body,
                calls=calls,trace=trace,metrics=outcome(p,actions,body,stop))

def dry():
    p=dict(id='dry',prompt='Test',want='retrieve',record='DISK-11',response='Archive evidence',acceptable=['REED'])
    def fake(packet):
        count=len(packet['messages'])
        if count>4:
            assert packet['messages'][-1]['content']==p['response']
            return dict(message=dict(content='REED'),finish_reason='stop'),dict(tokens=9)
        name,d=('tool_search',dict(query='read_record')) if count==2 else ('read_record',dict(id=p['record']))
        assert packet['tools'][0]['function']['name']==name
        return dict(message=dict(tool_calls=[dict(id=str(count),function=dict(name=name,arguments=d))]),finish_reason='tool_calls'),dict(tokens=8)
    assert play(p,'native',fake)['metrics']['complete']
    for wrong in ('read_record DISK-11','CATALOG','please activate tool_search for me'):
        r=play(p,'native',lambda msg: (dict(message=dict(content=wrong),finish_reason='stop'),dict(tokens=9)))
        assert r['trace']==['answer'] and r['actions']==[] and not r['metrics']['complete']
    print('Verified sequence, no text-based lookup')
