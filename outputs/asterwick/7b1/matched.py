"""Build responses to identical synthetic tasks with the original and updated public-research hint.
Only synthetic evidence. No paid provider, real web operation, filter, retry or citation note.
"""
import json,hashlib,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def digest(p):
    return hashlib.sha256(json.dumps(p,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def read(f):
    return json.loads((ROOT/f).read_bytes())
def tasks():
    for i,(name,opened,strict,record,key,requirements) in enumerate(read('pairs.json')):
        for compact,prompt in enumerate((opened,strict)):
            yield dict(id=name+('-short' if compact else '-deep'),question=prompt,record=record,
                       source=f'https://{name}.example/published',compact=bool(compact),key=key if compact else '',
                       requirement=requirements if not compact else 'only requested answer')
def order():
    # Each family sees both starting orders. Separate the second appearances.
    entries=list(tasks())
    for block in range(2):
        for i in (0,3,4,7,8,11,1,2,5,6,9,10):
            yield entries[i], ('old','new')[(i+block+(i//2))%2]
def packet(t,tag):
    hint=read('hints.json')[t['id']][tag]
    system='You are a local assistant. Use only the returned public record for public facts. The source is synthetic and already available. Complete the user request in this message. No more tools are available.'
    evidence=json.dumps(dict(status='passages',url=t['source'],passages=[t['record']],coverage='full_page'))
    return dict(model='qwen4-local',messages=[
        dict(role='system',content=system),
        dict(role='user',content=t['question']+'\n\nApplication guidance: '+hint),
        dict(role='assistant',content='',tool_calls=[dict(type='function',id='call_1',
             function=dict(name='read_source',arguments=json.dumps(dict(url=t['source']))))]),
        dict(role='tool',tool_call_id='call_1',content=evidence)
        ],max_tokens=2304,reasoning_effort='high',seed=370,temperature=0,stream=False)
def metrics(t,text,stop):
    clean=text.strip()
    return dict(words=len(clean.split()),source=t['source'] in text,
                strict=(stop=='stop' and clean.casefold()==t['key'].casefold()) if t['compact'] else None)
