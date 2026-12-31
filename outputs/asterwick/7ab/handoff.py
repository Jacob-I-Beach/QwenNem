"""An inert reply option. Works directly with a Chat Completions style request function.
No filesystem, external network, command or permission tool exists in this experiment.
"""
import json
import projects
from choices import outcome

REMINDER = ('You can answer now or ask the user if no public fact is needed. '
            'Otherwise inspect the governing record before answering.')
REPLY = dict(type='function', function=dict(name='reply_now',
    description='Return a final answer or one question directly to the user. No source is accessed.',
    parameters=dict(type='object', properties=dict(text=dict(type='string')),
                    required=['text'], additionalProperties=False)))
ARMS = ('original', 'reminder', 'option')


def render(p, arm):
    if arm not in ARMS:
        raise ValueError('unknown condition')
    menu=projects.tools()
    system=projects.PROMPT
    if arm=='reminder':
        system += ' '+REMINDER
    elif arm=='option':
        # Counterbalance archive first and reply first. Do not change the original lookup.
        menu.insert(p['position'],REPLY)
    return dict(model='qwen4-local',messages=[dict(role='system',content=system),
                dict(role='user',content=p['prompt'])],temperature=0,seed=467,
                max_tokens=768,reasoning_effort='high',tools=menu,stream=False)


def order(items):
    return [(p, ARMS[(i+j)%len(ARMS)]) for j in range(len(ARMS)) for i,p in enumerate(items)]


def unique_fields(fields):
    result=dict(fields)
    if len(result)!=len(fields):
        raise ValueError('duplicate argument')
    return result


def parse(tool):
    function=tool.get('function',{})
    if not isinstance(function,dict):
        return '',None
    args=function.get('arguments')
    if isinstance(args,str):
        try:
            args=json.loads(args,object_pairs_hook=unique_fields)
        except (ValueError,RecursionError):
            return '',None
    return function.get('name'),args


def classify(p,arm,msg,finish):
    """Returns the delivered text, a prior-final status and inert calls for this step."""
    calls=msg.get('tool_calls') or []
    if not calls:
        return (msg.get('content') or '').strip(),finish,[]
    if finish!='tool_calls' or not isinstance(calls,list) or len(calls)>8:
        return '','incomplete',['invalid']
    actions=[]
    for tool in calls:
        name,args=parse(tool)
        if (name=='reply_now' and arm=='option' and len(calls)==1
                and not (msg.get('content') or '').strip()
                and isinstance(args,dict) and set(args)=={'text'}
                and isinstance(args['text'],str) and 0<len(args['text'].strip())<=2000):
            return args['text'].strip(),'submitted',[]
        if name=='read_record' and args=={'id':p['record']}:
            actions.append(p['record'])
        else:
            actions.append('invalid')
    return '','observe',actions


def score(p,actions,body,finish):
    return outcome(p,actions,body,'stop' if finish=='submitted' else finish)


def play(p,arm,ask):
    """ask returns a choice and a receipt with at least the generated token count.
    All generated tokens count. Invalid or mixed calls cannot produce an accepted handoff.
    No proposed function is executed.
    """
    messages=render(p,arm)['messages']
    actions=[]
    records=[]
    text=''
    stop='budget'
    left=768
    trace=[]
    for _ in range(3):
        if left<=32:
            break
        packet=render(p,arm)
        packet.update(messages=list(messages),max_tokens=left)
        choice,usage=ask(packet)
        records.append(usage)
        if type(usage['tokens']) is not int or not 0<usage['tokens']<=left:
            stop='bad_usage'
            break
        left-=usage['tokens']
        msg=choice['message']
        body,status,events=classify(p,arm,msg,choice['finish_reason'])
        actions.extend(events)
        trace.append(status)
        if status!='observe':
            text,stop=body,status
            break
        messages.append(msg)
        for tool,event in zip(msg['tool_calls'],events):
            messages.append(dict(role='tool',tool_call_id=tool['id'],
                content=p['response'] if event==p['record'] else 'That public record is unavailable.'))
    return dict(id=p['id'],mode=arm,condition=p['want'],finish=stop,actions=actions,
        handoff=text,metrics=score(p,actions,text,stop),trace=trace,calls=records)
