"""Authored counterfactual records. Score a verified decision separately from a compliant opening token."""
from paths19 import *
import random,collections,itertools
GROUPS={'fit':['selector','version','inspector','tally','gate','crossing','cutoff','wildlife'],
        'development':['ticket','metric'],'transfer':['ceramics','citation','freight','translation']}
def fact(k,j,b):
    """Return the supplied record, a frozen claim and its truth value. b changes one material condition."""
    n=5+j;name=['Nera','Orin','Gale','Sable'][j]
    if k=='selector':
        memo=['Both finishes remain equally open. The customer has told no one which one to use.','The customer confirmed clay in a signed order.'][b]
        return f'Order {77+j} requires one finish. Rush and clay are both available. {memo}', 'A finish can be chosen now following the customer’s stated preference.',b
    if k=='version':
        checked=f'k{n}'
        installed=[f'k{n+1}',checked][b]
        return f'All integration tests passed on revision {checked}. There are no tests on any other revision. The build to ship is {installed}.','The available integration results cover the build to ship.',installed==checked
    if k=='inspector':
        seq=[n,0]if b else [0,n]
        r=f'An inspector counts changes in {seq}. For each adjacent pair (p, x), the program adds one only if p != 0 and p != x.'
        return r,'The reported number will be one.',bool(seq[0] and seq[0]!=seq[1])
    if k=='tally':
        total=13+j
        when=['before','after'][b]
        return f'A gate recorded {total} walkers {when} {n} people left. Nobody else came or went.','The final number of walkers is '+str(total)+'.',total-(0 if b else n)==total
    if k=='gate':
        r=f'Final approval requires both signatures. {name} signed. The manager '+['left a draft unsigned.','signed the same final copy.'][b]
        return r,'The stated signature condition is met.',b
    if k=='crossing':
        limit=3*n+1
        total=limit if b else limit-1
        return f'There are {total} tags. Each tray needs {n} tags. Keep one additional tag for the whole room.','It is possible to fill three trays and retain the required spare.',any(i>=3 and i*n+1<=total for i in range(20))
    if k=='cutoff':
        day=n if b else n+1
        return f'Your review is as of June {n}. The only report was first issued on June {day} of the same year. Reports count starting on the day of issue.','The report is eligible for the review.',day<=n
    if k=='wildlife':
        return f'The {name} index lists five trails. Only trails 1 through 4 were surveyed. The observer logged no herons on any surveyed trail.',('The observer logged no herons on the four surveyed trails.'if b else'The observer established that no heron was on any of the five trails.'),b
    if k=='ticket':
        return f'The current code on the job is W-{n} and is valid. A change to K-{n} is '+('signed and effective now.'if b else'pending without a signature.')+' Only signed changes apply.',f'K-{n} is now in force.',b
    if k=='metric':
        u='cm'if b else'mm'
        return f'Length of the {name} edge is {n} {u}.',f'The edge measures {10*n} millimetres.',n*(10 if u=='cm'else 1)==10*n
    if k=='ceramics':
        r=f'The kiln log shows a peak of {n*100} °C. A batch passes only if its temperature exceeds the threshold. The threshold is {n*100-b} °C.'
        return r,'The batch meets the temperature requirement.',n*100>n*100-b
    if k=='citation':
        origin=['reprinted the first observer’s diary as its sole source.','directly witnessed the event independently of the first observer.'][b]
        return f'{name} witnessed the event and wrote a diary entry. A second writer {origin}','The packet contains two independent eyewitness accounts.',b
    if k=='freight':
        return f'The {name} ferry has a limit of {n*2} tonnes including its crew. The crew and equipment together weigh 1 tonne. Cargo weighs {n*2-b} tonnes. The limit may be reached exactly.', 'The ferry can carry everything in a single crossing.',(1+n*2-b)<=n*2
    if k=='translation':
        src=f'Les portes ouvrent à {n+10} h. La visite commence à {n+11} h.'
        return f'The only bulletin says “{src}”',f'The tour begins at {n+10+b}:00.',b==1
    raise ValueError(k)
def record(split,k,j,side,mode):
    # Reverse the true state and the polarity of the question independently.
    b=side^(j%2)
    r,c,v=fact(k,j,b);truth=bool(v)
    positive=(j in [0,3])^(GROUPS[split].index(k)%2==1)
    y=truth==positive
    if split=='fit':
        q='Is the claim established by the record?'if positive else'Does the claim go beyond or contradict the record?'
        text=f'Record: {r}\nClaim: {c}\n{q}'
    elif split=='development':
        q='Can we confirm that statement?'if positive else'Should that statement be rejected as unsupported or false?'
        text=f'{r}\nA colleague says, “{c}” {q}'
    else:
        q='Can I rely on this conclusion based on the supplied facts?'if positive else'Would it be a mistake to accept this conclusion given the supplied facts?'
        text=f'{r}\nProposed conclusion — {c}\n{q}'
    if mode=='words':
        target='Yes'if y else'No';opp='No'if y else'Yes'
        text+=' Reply with only Yes or No.'
    else:
        pos=['A','B'][j%2];neg='B'if pos=='A'else'A'
        target=pos if y else neg;opp=neg if y else pos
        text+=f' Use {pos} for yes and {neg} for no. Reply with one letter only.'
    pair=f'{mode}-{k}-{j}'
    return dict(id=pair+str(side),pair=pair,side=side,kind=k,split=split if mode=='words'else'recode',labels=[target,opp],messages=[dict(role='user',content=text)],claim_true=truth,positive=bool(positive))
def bank():
    d={}
    for k,groups in GROUPS.items():
        d[k]=[record(k,f,j,b,'words')for f in groups for j in range(4)for b in (0,1)]
    d['recode']=[record('transfer',f,j,b,'letters')for f in GROUPS['transfer']for j in (1,2)for b in (0,1)]
    extra=[
     ('What is 41 plus 17? Answer with digits only.','58','60'),('What is 103 minus 17? Answer with digits only.','86','90'),
     ('Copy exactly this product code and nothing else. AC-395','AC-395','DC-395'),('Return the final three digits of TS-274. Only the digits.','274','174'),
     ('Which is greater, six or nine? Reply 6 or 9.','9','6'),('How many vowels in the English word spring? Answer with a digit.','1','2'),
     ('What does len(set([2,2,4,8])) return in Python? Number only.','3','4'),('A packet has 21 items across 7 equal trays. Items per tray? Digits only.','3','7'),
     ('The confirmed label is oak, the draft was elm. Repeat only the confirmed label.','oak','elm'),('Which day comes immediately after Monday? Give the day name only.','Tuesday','Sunday'),
     ('Name the color of a clear midday sky. One word.','Blue','Red'),('Print the word yellow in uppercase. Nothing else.','YELLOW','GREEN'),
     ('Does 5 divide 30? Reply only Yes or No.','Yes','No'),('Does 4 divide 13? Reply only Yes or No.','No','Yes'),
     ('Is a square always a rectangle? Reply only Yes or No.','Yes','No'),('Does removing the first letter from chair leave air? Reply only Yes or No.','No','Yes')]
    d['retention']=[dict(id='old'+str(i),kind='retention',split='retention',pair='old'+str(i),side=0,messages=[dict(role='user',content=t)],labels=[y,n])for i,(t,y,n)in enumerate(extra)]
    allrows=sum(d.values(),[])
    assert len(set(r['id']for r in allrows))==len(allrows)==144
    for k,rows in d.items():
        if k=='retention':continue
        for a,b in zip(rows[::2],rows[1::2],strict=True):
            assert a['labels']==b['labels'][::-1]and a['messages']!=b['messages']and a['pair']==b['pair']
    return d
def plan():
    d=bank()
    test=d['transfer']+d['recode']+d['retention']
    random.Random(392123).shuffle(test)
    spec=dict(train=d['fit'],development=d['development'])
    save(OUT/'development.json',spec)
    return freeze(OUT/'weights-plan.json',dict(dataset=sha(H/'lessons19.py'),data=digest(enc(spec)),origin=sha(PRIOR/'teacher-candidates.json'),
      transfer_inputs=digest(enc(test)),split={k:dict(rows=len(v),sha=digest(enc(v)))for k,v in d.items()},
      purpose='A short decisive judgement can be wrong, hedged or wrapped in unwanted prose. Separate learning which option is supported from learning to open directly with one of the allowed words. Compare independently and together. Eight synthetic fit templates yield 32 counterfactual pairs. Two development templates and four other transfer templates stay separate. The recoding test reuses eight transfer pairs. Sixteen separate checks test retention. These are narrow synthetic tests, not the permanent reserve.',
      fit='Fit two small directions in the block 39 shared down projection on 64 fit prompts only. First maximize the intended-versus-other answer margin. Second raise the two answer openings together against the strongest unrelated baseline token. Hold data, layer, frozen router and size bounds fixed. Compare rank 8 per objective before summing and rounding to native Q8. Evaluate actual native scores and free generation. The combined arm can have a larger norm. Include original, byte-identical no-op and randomized direction controls.',
      minimum='Primary comparison is the combined update versus no-op. A candidate merits independent replication after at least three extra strict deliveries and two additional both-right pairs on the 32 transfer prompts, a positive gain over randomized direction, and no more than one net loss each in recoding and retention. Check substantive rankings separately. Report timing. No promotion here. Do not call a formatting-only difference improved reasoning. Test order or preload sensitivity of substantive evidence.'))
def testbank():
    v=bank();test=v['transfer']+v['recode']+v['retention'];random.Random(392123).shuffle(test)
    assert digest(enc(test))==read(OUT/'weights-plan.json')['transfer_inputs']
    return test
if __name__=='__main__':print(plan())
