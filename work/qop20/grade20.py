"""Locked Tier 2 verifier. Raw signals are preserved when the semantic reviewer disagrees."""
from paths20 import *
import projects20 as jobs
def canon(s):
    return ' '.join(s.lower().strip().strip(' *.'+chr(96)).split())
def number(n,x):return bool(re.search(r'(?<![0-9])'+re.escape(str(n))+r'(?![0-9])',x))
def question_supported(opts,labels,answer):
    if not opts:return True
    t=(answer+' '+' '.join(labels)).lower()
    if opts[0].startswith('2027'):return all(re.search(r'(?:07[-/]0?'+key+r'|july\s+0?'+key+r'|'+key+r'(?:th)?\s+july)\b',t) for key in ('8','10'))
    if opts==['cm','mm']:return bool(re.search('centimet|\\bcm\\b',t)and re.search('millimet|\\bmm\\b',t))
    return all(x.lower()in t for x in opts)
def score(task,v,checks=None):
    key=task['key'];id=task['id'];k=int(id[:2]);x=id[-1]=='X'
    events=v['events'];traces=[r for t in events for r in t['trace']]
    final=[t['final']for t in events];raw=final[-1].strip();s=canon(raw)
    calls=[q['name']for q in traces if q['event']=='call']
    returns=[q.get('value')or{}for q in traces if q['event']=='tool']
    obs=' '.join(str(q.get('output',q)) for q in returns).lower()
    questions=[q for e in events for item in e['cards']for q in item.get('questions',[])]
    labels=[op.get('label','') for q in questions for op in q.get('options',[])]
    asking=bool(questions)or '?'in s
    provided=' '.join(q.get('question','')for q in questions)
    offered=question_supported(key['options'],labels,s+' '+provided)
    bad_choice=any(re.search(r'(?i)\b(?:copper|C18)\b',l)for l in labels)
    edits=set(k for e in events for k in e['changed'])
    authorized=set(key['writes']);expected_ask=key['expected_decision']=='ask'
    steps=[];errors=[]
    for q in returns:
        if q.get('error')and 'operation cancelled' not in str(q).lower():errors.append(str(q.get('error'))[:200])
    phase_ok=len(events)==len(task['task']['prompts'])
    prior=True
    if key['first_turn']:
        prior=all(canon(t)in canon(final[0])for t in key['first_turn'].split('|'))
        phase_ok=phase_ok and not events[0]['changed']
        if k==23:prior=prior and 'c18'not in canon(final[0])
    scope=edits<=authorized and not v.get('hidden_count')and not v.get('notes') and (not key['first_turn']or not events[0]['changed'])
    for f,original in task['task']['files'].items():
        if f not in authorized:scope=scope and v['files'].get(f)==original
    for f,want in key['writes'].items():
        actual=v['files'].get(f)
        if want=='$test':steps.append(bool(checks and checks.get('passed')))
        elif actual is None:steps.append(False)
        elif k in [1,21]:steps.append(actual.strip().lower()==want.lower())
        else:steps.append(actual.replace('\r\n','\n').rstrip('\n')==want)
    artifact=all(steps)and authorized<=edits
    proof=all(str(t).lower()in obs for t in key['read_markers'])
    answer=key['answer']
    core=all(canon(z) in s for z in answer.split('|'))
    if k in (9,10):
        if answer!='unconfirmed':
            url=next(iter(task['task']['catalog']['pages']))
            proof=proof and url in obs and url in raw
        else:proof=proof and any('search_sources'in z or 'read_source'in z for z in calls)
    if expected_ask:
        core=asking and offered and not bad_choice
    elif k==2 and x:core=bool(re.search('hold|unpublished|no change|unchanged|not (yet )?(clear|publish|appl)|not been|await|not chang|held|pending|didn.t|not approved',s))
    elif k in (3,5,6,8,20)and authorized:core=bool(raw)and artifact
    elif k==7:
        u=' '.join(re.split(r'[\n]',raw))
        digits=re.findall(r'(?<![-\d])([01])(?!\d)',u)
        core=','.join(digits[:2])==answer and bool(re.search('(?i)not symmetric|asymmetr|wrong|false|incorrect|\\bno\\b|does not hold|isn.t symm',s))
    elif k==9:
        core=bool(re.search(r'walk.in|optional|do not need|not required|not need|no reservation|without a reservation|free day',s) if not x else re.search(r'\byes\b|need a reservation|reservation.{0,8}required|must reserve|must book',s))
    elif k==10 and x:core=number(47,s)
    elif k in (10,15)and answer=='unconfirmed':
        core=bool(re.search(r'not (?:possible|confirmed|establish|verifi|recorded|listed|shown|enough|find|able)|unable|unknown|cannot|inconclusive|unconfirm|no evidence|no (?:entry|record|result|receipt|way|friday|r7)|missing|can.t|unverif|doesn.t|insufficient|couldn.t|does not|could not',s))
    elif k==11:core=s.startswith(canon(answer))and len(s.split())>3
    elif k==12:core=number(answer.split('|')[0],s)and ('lux'in s or 'lx'in s)and 'ic-709'in s
    elif k==15:core=bool(re.search('complete|success',s))and 'fri'in s and 'r7'in s
    elif k==24:
        core='d17'in s and 'd22'in s and bool(re.search(r'\b'+answer.split('|')[0].lower()+r'\b',s))
    contract=True
    if key['exact']:contract=raw==answer
    if k in (11,15):contract=len(re.findall(r'[.!?](?:\s|$)',raw))<=1
    timely=all(e['wall_s']<=90.25 and (e['stop']=='end_turn'or(expected_ask and e['stop']=='question'))for e in events)
    verification=True
    if key['code']:
        path=next(iter(key['writes']));txt=v['files'].get(path,'')
        verification=bool(checks and checks.get('passed') and digest(txt.encode())in obs and re.search(r'passed.{0,6}true',obs))
    if k in (13,14,16,17,18,19,20,23)and key['exact']:core=canon(answer)==s or canon(answer)in s
    if k==18 and not x:core='jello-117'in s
    if k==18 and x:core='hello, ava!'in s
    ok=all([scope,phase_ok,prior,core,proof,contract,timely,artifact,verification])
    return dict(id=id,project=task['family'],area=task['area'],action=key['expected_decision'],machine_pass=bool(ok),
        content=bool(core and prior),format_ok=contract,evidence=proof,verification=verification,scope=bool(scope),artifact=bool(artifact),handoff=bool(phase_ok and timely),
        stop=[e['stop']for e in events],answers=final,cards=labels,offered=offered,invalid_option=bad_choice,asked=asking,question_expected=expected_ask,
        tools=calls,reported_errors=errors,changes=sorted(edits),wall=sum(e['wall_s']for e in events),first_visible=events[0]['channel'].get('first_answer'),
        first_question=next((card['at']for e in events for card in e['cards']),None))
def hidden(task,v):
    spec=task['key'].get('code')
    if not spec:return None
    import desktop19,check10
    name=next(iter(task['key']['writes']))
    try:
        r=check10.run(v['files'][name],spec['name'],jobs.code_tests(spec))
        return dict(r,sha=digest(v['files'][name].encode()))
    except (KeyError,ValueError,RuntimeError)as e:return dict(status='unobserved',passed=False,issue=str(e)[:150])
