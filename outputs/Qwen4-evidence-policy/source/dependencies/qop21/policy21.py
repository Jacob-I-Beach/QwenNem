"""Budget selection independent of the task bank. Reads only a request, returned tool messages and elapsed time."""
import re,json
HEAVY=[
 ('proof or optimization',r'\b(?:maximi[sz]e|minimi[sz]e|minimum possible|maximum possible|cheapest|fewest|optimal|probability|expected value|counterexample|derive|prove|how many different|all feasible)\b'),
 ('nontrivial programming',r'\b(?:debug|implement|refactor|regression|algorithm|one-pass|iterator|unit tests?|patch the|fix the (?:bug|function|implementation|method))\b'),
 ('explicit comparison',r'\b(?:percentage (?:increase|decrease|change)|relative change|weighted average|compound interest|annualized|reconcile|break.even)\b')]
def first(user):
    triggers=[k for k,r in HEAVY if re.search(r,user,re.I)]
    if len(re.findall(r'\b\d+(?:\.\d+)?\b',user))>=3 and re.search(r'\b(?:total|rate|sum|difference|increase|decrease|percent|how many|combined|average|cost|calculate)\b',user,re.I):
        triggers.append('several operands in the request')
    return triggers
def observations(q):
    def visible(x):
        if isinstance(x,str):return x
        if isinstance(x,list):return '\n'.join(visible(a)for a in x)
        if isinstance(x,dict):return visible(x.get('text',x.get('output','')))
        return ''
    return [visible(m.get('content',''))for m in q.get('messages',[])if m['role']=='tool']
def later(user,observed):
    if not observed:return []
    text='\n'.join(observed)[-32000:]
    reasons=[]
    if re.search(r'(?:\bambiguous\b|\bconflict(?:ing)?\b|not yet decided|not (?:been )?(?:chosen|settled|selected)|still (?:open|deciding)|awaiting (?:a |the )?(?:choice|decision)|supersed|overrides? |except(?:ion)?\b|withdrawn|replaced by|newer revision|approval (?:is )?(?:missing|pending)|was not applied|has changed since)',text,re.I):
        reasons.append('exception, conflict or unresolved authority')
    if re.search(r'(?:no_results|no_matching_passage|no_snapshot|"passed"\s*:\s*false|failed check|time[ -]?out|not found|does not exist|unable to read|connection failed|no such file|invalid argument)',text,re.I):
        reasons.append('failed or inconclusive lookup or check')
    if re.search(r'\b(?:how many|can (?:we|i|the)|total|per hour|fits?|enough|cost|due|remaining|calculate|pays?|owed|pay|percent|average|mean|difference|late|budget|rate|count|capacity|balance|earliest|sum|left over|revenue|eligible|billed|quote|price|weight|how much|score|faster|winner|wins?)\b',user,re.I):
        # Do not let digits in a pathname or an internal ID alone trigger a calculation.
        values=re.findall(r'(?<![\w./\\-])\d+(?:\.\d+)?(?![\w/\\-])',text)
        if len(values)>=3:reasons.append('multiple observed quantities')
    if re.search(r'\b(?:function|code|python|script|returns?|produces?|print)\b',user,re.I) and re.search(r'\b(?:def |return |for .+ in |while )',text):
        reasons.append('source semantics')
    if len(observed)>=5:reasons.append('long tool sequence')
    return reasons
def malformed(user,reply,finish):
    if finish=='length':return ['generation limit']
    if finish!='stop':return []
    s=reply.strip()
    if not s:return ['missing final text']
    if re.search(r'(?i)\b(?:json array|json object)\b',user) and re.search(r'(?i)\b(?:only|just|nothing else)\b',user):
        try:t=json.loads(s)
        except ValueError:return ['invalid JSON']
        if isinstance(t,dict)!=bool(re.search('json object',user,re.I))or not isinstance(t,(dict,list)):return ['wrong JSON container']
    if re.search(r'(?i)\b(?:integer|number|digits|percentage) only\b|\b(?:only|just) (?:the |an? )?(?:integer|number|digits|percentage)\b',user):
        if not re.fullmatch(r'[-+]?\d+(?:[.,]\d+)?%?',s):return ['non-scalar answer']
    if re.search(r'(?i)\b(?:one line only|a single line|only one line|just one line)\b',user)and '\n'in s:return ['multiple lines']
    return []
def decision(arm,user,seen,was_high,elapsed):
    assert arm in 'ABC'
    if arm=='A':return True,['always high']
    init=first(user)
    if init:return True,init
    if arm=='B':return False,['initial decision retained']
    if was_high:return True,['prior escalation retained']
    trigger=later(user,seen)
    if trigger and elapsed<=60:return True,trigger
    return False,['less than 30 seconds left'if trigger else'no escalation signal']
def tests():
    user='What is the total in the attached sheet?'
    source='{"details":"Section 9. Item cost 24 and setup cost 21."}'
    assert not decision('B',user,[source],False,5)[0]
    assert not decision('C',user,[],False,0)[0]
    assert decision('C',user,[source],False,5)[0]
    assert decision('C',user,[],True,81)[0]
    assert not decision('C',user,[source],False,61)[0]
    assert not decision('C','Copy the literal string No_results.',[],False,0)[0]
    assert later('Do we have a signed record?',['no_results'])
    assert all(decision(k,'What is the probability of a match?',[],False,0)[0]for k in 'ABC')
    assert malformed('Just the number.','45 or 70','stop')
    assert not malformed('Just the number.','45','stop')
    assert malformed('Send only a JSON array.','[1,]','stop')
    assert not malformed('Send only a JSON array.','[1,2]','stop')
    assert not later('Give the exact title.',['Notes from 1994, 1999 and 2001.'])
    assert not observations({'messages':[{'role':'user','content':'no_results'}]})
    return 14
if __name__=='__main__':print(tests())
