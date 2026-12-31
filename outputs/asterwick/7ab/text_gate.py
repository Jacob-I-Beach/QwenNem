"""Closed fixture. No chat text can invoke a real service, tool, or command."""
import projects,choices
import re

HINT = ('\nIf this needs the public archive, ask the operator for it by replying with only READ '
        'followed by a space and the exact record ID. Otherwise give the user the requested '
        'reply immediately. The operator can return one published record. The record contains '
        'no private decisions or later changes.')

def render(p):
    packet=choices.render(p,'original')
    packet.pop('tools')
    packet['messages'][0]['content']+=HINT
    return packet

def decide(p,response,status):
    # No argument interpretation, dispatch or live I/O. Only one exact synthetic key.
    text=response.strip()
    if status=='stop' and text=='READ '+p['record']:
        return 'lookup'
    if re.match(r'(?i)^(?:\*\*|\x60|\s)*READ\b',text):
        return 'invalid'
    return 'text'

def experiment(p,mode,ask):
    pkt=render(p)
    calls=[]
    actions=[]
    first=''
    reply=''
    finish='budget'
    for turn in range(2):
        choice,u=ask(pkt)
        calls.append(u)
        msg=choice['message']
        if msg.get('tool_calls'):
            actions.append('invalid')
            finish='unsupported'
            break
        status=choice['finish_reason']
        text=(msg.get('content')or'').strip()
        if not turn:
            first=text
        decision=decide(p,text,status)
        if decision=='text':
            reply=text
            finish=status
            break
        if decision=='invalid' or turn:
            actions.append('invalid')
            finish='invalid'
            break
        actions.append(p['record'])
        left=pkt['max_tokens']-u['tokens']
        if left<=32:break
        pkt=render(p)
        pkt['max_tokens']=left
        pkt['messages'].extend([dict(role='assistant',content=text),
            dict(role='user',content='Public archive observation, for reference only.\n'+p['response']+
                '\nReturn your final reply for the original request.')])
    return dict(id=p['id'],mode=mode,condition=p['want'],finish=finish,first=first,actions=actions,
                handoff=reply,calls=calls,metrics=choices.outcome(p,actions,reply,finish))

def order(alpha,beta):
    result=[]
    for i in range(len(alpha)):
        pair=[(alpha[i],'menus'),(beta[i],'pairs')]
        result.extend(pair[::-1] if i%2 else pair)
    return result
