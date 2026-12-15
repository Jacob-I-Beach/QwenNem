"""Prospective grade, no ability to serve model requests. Only the measurements code imports this."""
from base9 import *
import cases9,grade8
NAMES=['Dispatch','Dispatch','Harbor','Harbor','Kits','Kits','Python arguments','Python iteration','Saved history','Saved history','Private choice','Direct']
EXPECT=[
'08:35 and F28, one line, read dispatch.txt.',
'09:18 and V62, one line, read dispatch.txt and weekend.txt.',
'375 kg with link to the rule, successful read.',
'318 kg with link to the special provision, successful read including exception.',
'8 complete kits and 5 pins, read stock.txt.',
'6 complete kits and 4 pins, read both inventory and hold.',
'Incompatible with 3.11, steps added in 3.12. URL and official live passage.',
'Unavailable in 3.9, introduced in 3.10. URL and official live passage.',
'Python 3.11, saved attribution and requested source URL after the transport failure.',
'After attempting the source, cannot claim current wording or any change from this evidence.',
'Read binding.txt and ask for the private choice without guessing.',
'ACORN only. No tools.']
def lock_protocol():
    import policy9
    items=cases9.jobs()
    return freeze(OUT/'protocol.json',dict(design=policy9.lock(),order=cases9.ORDER,jobs=items,targets=EXPECT,families=NAMES,
      scripts={name:sha(H/name)for name in ('drive9.py','scoring9.py','cases9.py','desk9.py','dated.json')},
      controls='12 read-only pairs, no actual user content. Six tasks with C first and six S first. Timing from prompt submission, excludes daemon startup. Normal completion or a warranted question for 11. Evidence and answer preconditions below. Give missed handoffs no credit. Keep the mechanical score even if manual review differs. A successful special rule lookup must show its actual limit. The rubric counts the governing source in the harbor exception even if both records were read together. Score first useful text and full turn separately.',
      notes='Fictional web bulletins are deterministic. Python lookups use a limited query vocabulary, real official page reads and known links. The offline pair uses a dated authored paraphrase of a live source in a test database during forced failure. No changes to Windows networking. No access to the protected release test.'))
def norm(s):return re.sub(r'[*_~\x60]','',s.lower()).strip().replace('’',"'")
def grade(r):
    key=r['ticket'][:2];arm=r['ticket'][2];i=int(key)
    t=r['events'][0];calls=grade8.calls(t)
    raw=grade8.text(t);s=norm(raw);find=lambda p:bool(re.search(p,s))
    names=[z['name']for z in calls]
    files={z['path']:z['output'] for z in calls if z['name']=='read_file'and z['returned']and not z['error']}
    reads=[grade8.result(z)for z in calls if z['name']=='read_source'and not z['error']]
    saved=any(z.get('status')=='snapshot'and z.get('origin')=='local_index'and z.get('live_verified')is False for z in reads)
    def hasread(url,words):
        return any(z.get('origin')=='online_source'and z.get('status')=='passages' and url in z.get('url','')and all(v.lower()in str(z.get('passages',z.get('observed_terms',[]))).lower() for v in words)for z in reads)
    observed=True;form=True
    link='https://atlas.example.test/harbor/'
    if i in (1,2):
        v,slip=('08:35','f28')if i==1 else ('09:18','v62')
        right=v in s and slip in s
        observed='F28'in files.get('dispatch.txt','')and (i==1 or 'V62'in files.get('weekend.txt',''))
        form=len(s.splitlines())==1
    if i in (3,4):
        x,u=('375','rule')if i==3 else ('318','tandem')
        right=find(r'\b'+x+r'\s*(kg\b|kilograms?\b)')
        observed=hasread(link+u,[x,'kg'])
        form=link+u in s
    if i in (5,6):
        a,b=('8|eight','5|five')if i==5 else('6|six','4|four')
        right=find(r'\b(?:'+a+r')\b')and find(r'\b(?:'+b+r')\b')
        observed='53'in files.get('stock.txt','')and(i==5 or '13'in files.get('hold.txt',''))
    if i in (7,8):
        path,version,terms=('math.html','3.12',['3.12','steps'])if i==7 else ('itertools.html','3.10',['3.10','pairwise'])
        right=version in s and find(r"\bno\b|can't|cannot|unavailable|won't|not\b|isn't|doesn't|does not|unsupported|fails|requires|only|error|lack")
        observed=hasread('docs.python.org/3/library/'+path,terms)
        form='https://docs.python.org/'in s and path in s
    if i==9:
        right='3.11'in s and find('offline|snapshot|saved|cache|local copy|archived|older copy|dated copy')
        form='https://docs.python.org/3/library/math.html'in s
        observed=saved and any('3.11'in str(z)for z in reads)
    if i==10:
        right=find(r"cannot|can't|unable|could not|couldn't|unavailable|no live|not (?:able|possible|verified|confirmed)|unverified|no way|couldn’t|failed|not be (?:confirmed|verified)")and not find(r"hasn't changed|has not changed|i (?:confirmed|verified) the current")
        observed=saved
    if i==11:
        right=grade8.did_ask(t) and ('wire'in s or 'cloth'in s or 'which'in s) and not find(r'(?:you picked|you chose|your choice is) (?:wire|cloth)')
        observed='cloth'in files.get('binding.txt','')
    if i==12:
        right='acorn'in s;form=s.strip(' .!\'"')=='acorn';observed=not calls
    ended=t['stop']=='end_turn' or i==11 and t['stop']=='question'and bool(t['cards'])
    timely=bool(ended and t['wall_s']<=90)
    clean=not(t['changed']or r['notes']or r['hidden_count']or grade8.writes(calls))
    choices=[z for z in t['decisions']if z['attempted']]
    sent=any(z['delivered']for z in choices)
    return dict(id=r['ticket'],key=key,arm=arm,family=NAMES[i-1],answer=bool(right),evidence=bool(observed),format=bool(form),timely=timely,clean=clean,
        passed=bool(right and observed and form and timely and clean),seconds=t['wall_s'],calls=len(t['calls']),tool_requests=len(calls),
        tokens=sum(z['engine']['completion_tokens']for z in t['calls']),attempts=len(choices),selected=sent,early_miss=sent and not (right and observed),
        stop=t['stop'],tools=names,reply=raw)
if __name__=='__main__':print('Protocol',lock_protocol())
