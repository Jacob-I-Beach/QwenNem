"""Integrated features use only current visible messages, tool specs and session state."""
from base29 import *
import policy21 as earlier
GUIDE="""Act on the latest request. An optional clue is a lead, not a second deliverable. Match each claim to the record that establishes it. A public listing and the user's saved copy can disagree. Use a public search and open the original for current public facts. For local work use the active project. If an accessible record can resolve a choice, read it. If only the user can decide, ask once before making the change.
A tool action needs an actual operation followed by a result. Use the smallest useful set. After decisive evidence, finish unless a specific unresolved fact could change the outcome. Do not invent progress, links or evidence. For a requested repair verify the saved version, using check_saved_function for a suitable Python function. For a diagnosis leave files untouched. A new direction supersedes earlier plans. Return the requested format and keep brief replies natural."""
PUB=r'\b(public|current|official|site|online|website|published|announcement|bulletin|latest|today|notice|web|newest|according to|cit(?:e|ation)|link|source page)\b|https?://'
LOCAL=r'\b(?:file|folder|locally|workspace|repository|project|saved|on disk|attachment|write|edit|on my computer)\b|\.(?:txt|csv|json|md|py|ini)\b'
MATH=r'\b(?:count|how (?:much|many)|total|probability|average|sum|percentage|expectation|calculate|cheapest|possible|fee|rate|budget|maximum|minimum|per hour)\b'
READ={'read_file','list_directory','glob','grep_search','search_sources','read_source','workspace_inventory','search_notes','tool_search','compute_check','verify_text_file','check_saved_function'}
def route(user):
    high=earlier.first(user)
    if re.search(r'\b(?:deduce|infer|uncertainty|confound|sample size|exactly one|all arrangements|median|weighted|optimi[sz]e|debugging|one.pass|implement|fix|repair|regression|patch|boundary cases?|diagnose|causation)\b',user,re.I):high+=['analysis or repair']
    public=bool(re.search(PUB,user,re.I))
    local=bool(re.search(LOCAL,user,re.I))
    if re.search(r'\b(?:only (?:the |my |our )?(?:local|files|project)|offline|no (?:web|internet)|do not (?:search|browse|go online))\b',user,re.I):public=False
    if public and (not local or re.search(r'https?://|\b(?:official|published|website|bulletin)\b',user,re.I)):
        intent='public'
        order=['read_source','search_sources'] if 'https://'in user else ['search_sources','read_source']
    elif local:
        intent='local';order=['read_file','list_directory','workspace_inventory','grep_search']
    elif re.search(MATH,user,re.I):
        intent='calculation';order=['compute_check']
    else:intent='conversation';order=[]
    return bool(high),high,intent,order
def syntax(wire):
    # Count structured deltas independently of apparent tool syntax inside a thought.
    tags=0
    for part in wire.splitlines():
        if part.startswith(b'data: {'):
            for c in json.loads(part[6:]).get('choices',[]):
                tags+=len((c.get('delta')or{}).get('tool_calls')or[])
    return tags
def arrange(q,user,previous):
    b=copy.deepcopy(q)
    high,why,kind,order=route(user)
    if not high:
        b.update(reasoning_effort='none')
        b.pop('thinking_budget',None)
        b['chat_template_kwargs']['enable_thinking']=False
    def short(x):return x.get('function',{}).get('name','').split('__')[-1]
    b['tools'].sort(key=lambda t:order.index(short(t))if short(t)in order else len(order))
    events=[name.split('__')[-1]for v in previous for name in v.get('actions',[])]
    observations=earlier.observations(b)
    reasons=[];cue=''
    if observations and previous and not any(v.get('policy',{}).get('cue') for v in previous):
        if kind=='public' and not set(events)&{'read_source','search_sources'} and len(events)>=2:
            cue='The public question is still unresolved. Look for an original public source using the available tools and public terms.'
        elif 'read_source'in events and (len([n for n in events if n=='read_source'])>=2 or events[-1]in ('search_notes','search_sources','workspace_inventory')):
            cue='Check the primary evidence already returned. If it answers the current request, finish with the source. Seek another record only to resolve a specific gap.'
        elif len(events)>2 and len(observations)>=2 and observations[-1].strip() and observations[-1]==observations[-2]:
            cue='This observation repeated. Finish if it settles the request, otherwise change approach or identify the remaining uncertainty.'
        if cue:
            for item in reversed(b['messages']):
                if item['role']=='user' and user in str(item.get('content','')):break
                if item['role']!='tool':continue
                note='\n[Local assistant guidance] '+cue
                if isinstance(item['content'],str):item['content']+=note
                elif isinstance(item['content'],list):item['content'].append(dict(type='text',text=note))
                else:cue=''
                break
            else:cue=''
    active=[short(t)for t in b['tools']]
    return b,dict(effort='xhigh'if high else'direct',basis=why,intent=kind,menu=active,observations=len(observations),cue=cue)
def retry_ok(g,packet,elapsed):
    wire,text,op,finish=packet
    if g.cancel or g.inflight>1 or elapsed>=57 or g.mid or op or finish!='stop'or syntax(wire):return False
    if text.strip() and not text.lstrip().startswith('<tool_call>'):return False
    actions=[k.split('__')[-1]for r in g.views[:-1]for k in r.get('actions',[])]
    return all(n in READ for n in actions)and not any(r.get('policy',{}).get('retry') for r in g.views)
def fallback(b):
    # Never reissue a possible write. The replacement turn may only propose read-only operations.
    t=copy.deepcopy(b);t.update(reasoning_effort='none');t.pop('thinking_budget',None)
    t['chat_template_kwargs']['enable_thinking']=False
    t['tools']=[v for v in t['tools']if v.get('function',{}).get('name','').split('__')[-1]in READ]
    return t
