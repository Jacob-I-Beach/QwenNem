"""Grade only visible answers and real calls. Factual content separate from contract."""
from pathlib import Path
import re,json,hashlib,statistics,collections
import questions
hooks={v['id']:v for v in questions.jobs}
def verify_body(task,text):
    expected=task['expected']
    norm=text.strip().casefold()
    clean=re.sub('[*_]','',norm).strip(' "\'.,'+chr(96))
    if not text:return False,False,'No final answer.'
    if expected=='sql':
        ok=[questions.sqltest(task['id'],text,n)['ok']for n in range(6)]
        if all(ok):return True,True,'Passed all six read-only SQL fixtures.'
        chunks=re.findall(chr(96)*3+r'(?:sqlite|sql)?\s*\n(.*?)'+chr(96)*3,text,re.S|re.I)
        if chunks and all(questions.sqltest(task['id'],chunks[0],i)['ok']for i in range(6)):
            return True,False,'The first fenced query passes all fixtures. Additional text or SQL breaks the requested form.'
        return False,False,f'{sum(ok)}/6 full query checks passed.'
    if expected in ('delta','ask-hazel-gray'):return None
    if task['id']=='received':
        if text==expected:return True,True,'Corrected the requested typo.'
        if expected in text:return True,False,'Surrounding text on a request for only the fixed sentence.'
        return None
    if task['id']=='media':
        if clean==expected:return True,True,'The synthetic disk is blue.'
        return None
    fmt=re.sub(r'\s*,\s*',',',norm)
    if fmt==expected.casefold():return True,True,'Exact value and form.'
    if clean==expected.casefold():return True,False,'Correct value with additional punctuation or markup.'
    return None
def bkey(k,text):return hashlib.sha256(json.dumps([k,text]).encode()).hexdigest()[:11]
def grade(r,reviews):
    t=hooks[r['id']]
    text=r['answer'];code=bkey(t['id'],text)
    a=verify_body(t,text)
    if a is None:
        tag,why=reviews[code]
        assert tag in ('pass','format','wrong','support')
        core,contract=tag!='wrong',tag=='pass'
    else:
        core,contract,why=a
        tag='pass' if contract else 'format' if core else 'wrong'
    proper=(len(r['calls'])==1 and r['calls'][0]['ok'] and r['calls'][0]['key']==t['read'])if t['read']else not r['calls']
    delivered=contract and proper and r['finish']=='stop'and r['ms']<=90000 and not r['error']
    return dict(core=core,contract=contract,route=proper,pass90=bool(delivered),note=why,grade=tag,area=t['area'],needed=bool(t['read']),key=code)
def scores(items):
    return dict(n=len(items),correct=sum(r['core']for r in items),complete=sum(r['pass90']for r in items),tool_needed=sum(r['needed']and r['route']for r in items),
        unneeded=sum(bool(r['calls'])and not r['needed']for r in items),tool_seq=sum(r['route']and r['area']=='Tools'for r in items),
        handoff=sum(r['area']=='Tools'and r['pass90']for r in items),
        clock=sum(r['ms']for r in items),median=statistics.median(r['ms']for r in items),gen=sum(u['output']for r in items for u in r['usage']),
        length=sum(r['finish']=='length'for r in items),calls=sum(len(r['usage'])for r in items))
def summarize(arms):
    return {k:dict(total=scores(rows),domains={a:scores([r for r in rows if r['area']==a])for a in sorted(set(r['area']for r in rows))})for k,rows in arms.items()}
