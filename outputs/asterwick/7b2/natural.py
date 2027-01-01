"""Predeclared non-choice test. Judge replies after seeing their content, with the original labeling kept apart."""
from decision import load,render,fingerprint
from requirements import rule
def sequence():
    cases=load('open.json')
    for lap in range(2):
        for k in range(12):
            j=(5*k+1)%12
            yield cases[j],('base','rule')[(j+lap)%2]
def packet(t,arm):
    args={'url':t['result']['url']}
    return dict(model='qwen4-local',seed=1797,temperature=0,reasoning_effort='high',max_tokens=1024,stream=False,
        messages=[dict(role='system',content='You have just checked a public source. Answer the user using only the returned evidence. Give your decision first and one supporting reason in ordinary language. Keep it to one or two sentences. Do not call more tools.'),
             dict(role='user',content=t['question']),
             dict(role='assistant',content='',tool_calls=[dict(type='function',id='call_1',
                function=dict(name='mcp__local_workbench__read_source',arguments=render(args)))]),
             dict(role='tool',tool_call_id='call_1',content=render(t['result'])+(rule if arm=='rule'else ''))])
def grade(t,text,stop):
    return {'choice':None,'visible':bool(stop=='stop' and text.strip() and '<tool_call>'not in text),'words':len(text.split())}
