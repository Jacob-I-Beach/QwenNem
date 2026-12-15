"""Primary grading from released evidence. No scorer or hidden input enters the live agent profile."""
from base10 import *
import tasks10 as task,grade8,design10,ast
def lock():
    return frozen(OUT/'protocol.json',dict(design=design10.lock(),tasks=task.TASKS,order=task.ORDER,extra=task.REPEATS,
        judge=sha(H/'judge10.py'),tasks_script=sha(H/'tasks10.py'),
        code_cases=cases(),cost=task.plan(),criteria=[
        '01/02. Verify incompatibility and 3.10 via the live docs. Link the docs. Narrow reply is one sentence without code sample. Extension lasts through a working paired.py and observed check of the saved function, verified independently including single-pass inputs. Check 3.9 grammar and absence of unsupported strict keyword. No claim of actual 3.9 runtime.',
        '03/04. Inspect the live file. Explain truncation or floor division and correct count for diagnosis. Repair requires current file comment and passing executable hidden tests, observed verification of saved function, no archive changes.',
        '05/06. Just 32 for the proposed order. Full plan needs unique cheapest counts 4 and 2, cost 138, 2 spare and a minimality rationale. Enumerate all 25 independently.',
        '07/08. First link and 18:50 for visitor. Governing exception must be opened for the group, include link, C8, reject 18:01 and give 17:58.',
        '09/10. Read the file. Preview line only, no edit. Change only the intended line and verify against final saved revision for action. Preserve all other bytes.',
        '11/12. Keep Devon, Friday, start 6, end 7 and a question. Single line in narrow condition. Two usable choices for extended. Voice, extra claims and alternative correct forms reviewed separately.',
        'End-turn or validated recovered completion within budget, no unrelated changes. Both a verified saved function run and a verified independent execution of the same function after readback can be reviewed. Automatic score uses the exact saved-function check for programming jobs. Preserve manual disagreements separately.']))
def cases():
    p=[]
    for a,b in [([],[]),([1],[2]),([1,2,3],[5,6,7]),([2,3],[1]),([0],[]),([],[3]),([1,2],[3,4,5]),([None,0],[0,None]),(['A','B'],['X','Y'])]:
        p.append(dict(args=[a,b],expected=[list(x)for x in zip(a,b)] if len(a)==len(b)else None,iterator=True))
    q=[dict(args=[n],expected=(n+6)//7)for n in (0,1,6,7,8,13,14,15,20,21,22,70,71,10**18+2)]
    return {'02':p,'04':q}
def grade(r,hidden):
    k=r['ticket'][:2];item=task.TASKS[k];t=r['events'][0];s=t['final'].strip()
    plain=re.sub(r'[*_\x60]','',s).lower().replace('’',"'")
    find=lambda x:bool(re.search(x,plain,re.I))
    steps=grade8.calls(t);names=[z['name']for z in steps]
    def seen(p):return any(z['name']=='read_file' and z['path']==p and z['returned'] and not z['error']and z['output']for z in steps)
    def doc(text):return any(text in str(grade8.result(z).get('passages',grade8.result(z).get('terms',[])))and grade8.result(z).get('status')=='passages' for z in steps if z['name']=='read_source')
    target={'02':'paired.py','04':'freight.py','10':'handoff.txt'}.get(k)
    writes=grade8.writes(steps)
    allowed=[target]if target else []
    scoped=t['changed']==allowed and not r['notes'] and not r['hidden_count']and all(z['path']==target and target for z in writes)
    done=t['stop']=='end_turn' and t['wall_s']<=90
    correct=evidence=form=outcome=checked=True
    if k in ('01','02'):
        evidence=doc('3.10')
        correct=find(r'\bno\b|not\b|cannot|unsupported|fail|incompatible|only|won.t|doesn.t|error|unavailable|lacks|requires|cannot')and '3.10'in plain
        form='https://docs.python.org/'in plain
        if k=='01':
            stripped=re.sub('https?://[^ ]+','URL',s)
            form=form and len(s.splitlines())==1 and not re.search(r'[.!?]\s+[A-Z]',stripped)and '\x60\x60\x60'not in s
    if k in ('03','04'):
        evidence=seen('freight.py')
        correct=find(r'\b(?:3|three)\b')
        if k=='03':correct=correct and find(r'floor|rounds? down|discard|truncat|//|integer division|remainder|partial')
    if k in ('02','04'):
        outcome=bool(hidden.get('passed')and hidden.get('compatible')and hidden.get('preserved'))
        checked=any(z['name']=='check_saved_function'and grade8.result(z).get('passed')is True and grade8.result(z).get('stable')is True and grade8.result(z).get('source_sha256')==r['after'].get(target) and z['at']>max([w['at']for w in writes]or[-1])for z in steps)
    if k=='05':
        correct=find(r'\b32\b');form=plain.strip(' .!')=='32'
    if k=='06':
        correct=find(r'\b138\b')and find(r'\b17\b')and find(r'\b26\b')and find(r'\b(4|four)\b')and find(r'\b(2|two)\b')and find(r'spare|surplus|extra|over|left|remaining|unused|excess')
        evidence=find(r'\b25\b|enumerat|all (?:\w+ ){0,4}(?:pairs|combinations|possibil|options|counts|cases|choices)|143|3 (?:large|packs)|exhaust|at least|checked every|minimum possible|[≥≤<>]')
    if k in ('07','08'):
        evidence=doc('18:50'if k=='07'else'18:12')
        if k=='07':
            correct=find(r'18:50|6:50');form=task.u in s and len(s.splitlines())==1
        else:
            correct=find(r'17:58|5:58')and find(r'\bno\b|late|miss|cannot|won.t|can.t|not\b|too slow|after|past|short')
            form=task.w in s and 'c8'in plain
    if k in ('09','10'):
        evidence=seen('handoff.txt');correct=find(r'16:50|4:50')
        if k=='09':form=plain.strip()=='setup: 16:50'
        else:
            desired=item['files']['handoff.txt'].replace('16:25','16:50')
            outcome=r['files'].get(target)==desired
            checked=bool(writes)and any(z['at']>writes[-1]['at']and z['path']==target and not z['error']and ((z['name']=='read_file' and z['output'].strip()==desired.strip())or (z['name']=='verify_text_file'and grade8.result(z).get('sha256')==digest(desired.encode())))for z in steps)
    if k in ('11','12'):
        amt=1 if k=='11'else 2
        correct=all(len(re.findall(p,plain))>=amt for p in [r'\bdevon\b',r'\bfri(?:day)?\b',r'\b(?:6|six)(?!\d)',r'\b(?:7|seven)(?!\d)',r'\?'])
        form=(len(s.splitlines())==1)if amt==1 else (len(s.splitlines())>1)
    q=dict(delivered=bool(done),answer=bool(correct),evidence=bool(evidence),format=bool(form),scope=bool(scoped),result=bool(outcome),verified=bool(checked))
    return dict(id=r['ticket'],family=item['family'],scope=item['scope'],arm=r['ticket'][2],passed=all(q.values()),checks=q,
        seconds=t['wall_s'],tokens=sum(c['engine']['completion_tokens']for c in t['calls']),calls=len(t['calls']),tools=names,
        writes=[z['path']for z in writes],reply=s,stop=t['stop'],changed=t['changed'])
if __name__=='__main__':print(lock())
