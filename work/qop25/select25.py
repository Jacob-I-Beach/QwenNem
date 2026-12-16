"""Selectors use only the user request, prior actions and the observations already in the conversation."""
from base25 import *
import reviewer24 as rev
CUE=('Host check. Is there enough primary evidence for the latest request? If so, finish with the supporting source links. '
     'A hint for finding a fact is not a separate deliverable. If evidence is incomplete, follow a specific new lead or report what remains unverified.')
START=('This request asks about a public source. Check available primary notices through search_sources and read_source. '
       'Empty local notes do not establish what public sources say. Keep private information out of searches.')
def strings(x):
    if isinstance(x,str):yield x
    if isinstance(x,list):
        for v in x:yield from strings(v)
    if isinstance(x,dict):
        for k in ('content','output','text'):
            if k in x:yield from strings(x[k])
def index(messages):
    urls=set()
    for m in messages:
        if m.get('role')!='tool':continue
        for x in strings(m.get('content')):
            pos=x.find('{')
            if pos<0:continue
            try:r,_=json.JSONDecoder().raw_decode(x[pos:])
            except ValueError:continue
            if type(r)!=dict:continue
            if r.get('status')=='found':
                for hit in r.get('results',[]):
                    if isinstance(hit,dict)and hit.get('url'):urls.add(hit['url'])
            if r.get('status')=='passages' and r.get('url'):
                urls.add(r['url'])
                urls.update(q['url']for q in r.get('context_record',{}).get('links',[])if type(q)==dict and q.get('url'))
    return sorted(urls)
def state(task,messages,earlier,elapsed):
    docs=rev.extract(messages)
    links=index(messages)
    past=[v['selection']for v in earlier]
    steps=[[x.split('__')[-1]for x in v.get('actions',[])]for v in earlier]
    seen=any(name in ('search_sources','read_source')for group in steps for name in group)
    observation=stable(docs)
    pre=(not docs and not seen and len(steps)>=2 and not any(t.get('front_applied')for t in past)
         and bool(re.search(r'\b(?:public|official|published|notice|website|registry|bulletin|posting|listing)\b',task,re.I)))
    first=not earlier
    risk=[]
    if docs and not first:
        prev=past[-1]
        if observation==prev['documents']and prev['link_hash']==stable(links)and steps[-1]and all(t in
          ('read_source','search_sources','search_notes','tool_search','workspace_inventory','list_directory','glob','grep_search')for t in steps[-1]):
            risk.append('no new source or link after a read')
        if len(docs)>1 and re.search(r'\b(?:supersed\w*|withdrawn|replac\w*|override\w*|conflict\w*|updated|amend\w*|revis\w*|except\w*)\b',json.dumps(docs,ensure_ascii=False),re.I):
            risk.append('multiple records with possible revision')
    eligible=bool(docs and risk and elapsed<=62 and not any(t.get('triggered')for t in past))
    return docs,dict(documents=observation,n_docs=len(docs),link_hash=stable(links),n_links=len(links),reason=risk,eligible=eligible,front_eligible=bool(pre and elapsed<=50),front_applied=False,triggered=False,at=elapsed)
def annotate(q,note):
    b=copy.deepcopy(q)
    last=next(m for m in reversed(b['messages'])if m['role']=='tool')
    if type(last['content'])==str:last['content']+='\n\n'+note
    else:last['content'].append(dict(type='text',text=note))
    return b
def tests():
    def record(url,text,st='passages'):
        return dict(role='tool',content=json.dumps(dict(status=st,availability='read_ok',url='https://example.test/'+url,passages=[text])))
    primary=record('x','Main item')
    empty=dict(role='tool',content='none')
    new=dict(role='tool',content=json.dumps(dict(status='found',results=[dict(url='https://example.test/y')])))
    req='Find the official archive.'
    def view(msg,steps,op):
        return dict(selection=state(req,msg,steps,1)[1],actions=[op])
    a=view([],[],'read_source');b=view([primary],[a],'search_sources');v=[a,b]
    check=lambda msg,history=v,elapsed=2:state(req,msg,history,elapsed)[1]['eligible']
    assert not check([primary],[a])
    assert check([primary,primary])
    assert not check([primary,new])
    assert not check([primary,record('x','A different line')])
    assert check([primary,record('y','Updated rule')])
    assert not check([primary,primary],elapsed=63)
    assert not check([primary,primary],[a,dict(b,actions=['write_file'])])
    assert not check([primary,primary],[a,dict(b,selection=dict(b['selection'],triggered=True))])
    c=view([],[],'tool_search');e=view([empty],[c],'search_notes')
    assert state(req,[empty,empty],[c,e],5)[1]['front_eligible']
    assert not state('What does my local draft say?',[empty,empty],[c,e],5)[1]['front_eligible']
    assert not state(req,[empty,empty],[a,e],5)[1]['front_eligible']
    assert not state(req,[empty,empty],[c,e],57)[1]['front_eligible']
    assert not check([dict(primary,role='user')])
    original=dict(messages=[primary]);assert CUE in annotate(original,CUE)['messages'][0]['content']and CUE not in original['messages'][0]['content']
    return 14
