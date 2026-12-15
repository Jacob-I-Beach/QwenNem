"""Allowlisted, versioned development sources only. No raw user chats or held-out projects are read."""
from paths20 import *
import zipfile,collections,unicodedata
def clean(v):
    return ' '.join(unicodedata.normalize('NFKC',v).casefold().split())
def messages(t):
    if isinstance(t,str):return [t]
    if isinstance(t,list):return sum((messages(x)for x in t),[])
    if not isinstance(t,dict):return []
    if t.get('role')=='user':
        a=t.get('content','')
        if isinstance(a,list):return [s.get('text','')for s in a if isinstance(s,dict)]
        return [a]if isinstance(a,str)else[]
    if 'role'in t:return []
    for k in ('messages','prompt','user_request','user_inputs','user','request','goal','task','view','state','input','observations','student_view','question','observation'):
        if k in t:
            r=messages(t[k])
            if r:return r
    return []
def groups():
    for path,name,keys in [('Qwen4-weight-transfer/teaching-data.zip','r1',['train','validation']),
            ('Qwen4-supervision/teaching-comparison.zip','sft',['decision','final'])]:
        with zipfile.ZipFile(O/path)as z:
            for key in keys:
                entries=[json.loads(v)for v in z.read(key+'.jsonl').splitlines()if v.strip()]
                yield name+'-'+key,path+'!'+key+'.jsonl','history',entries
    for k,p in [('shared','Qwen4-shared-transfer/learning.json'),('joint','Qwen4-daily-controls/development.json')]:
        doc=read(O/p);rows=doc if type(doc)==list else doc['train']+doc['development']
        yield k,p,'history',rows
    specs=[
      ('sources','Qwen4-training-data/development-examples.jsonl',''),('decisions','Qwen4-evaluation/teaching-decisions-v1.jsonl',''),
      ('field','Qwen4-field-study/teacher-development.jsonl',''),('paired','Qwen4-paired-projects/teacher-sft.jsonl',''),
      ('contrast','Qwen4-paired-projects/teacher-preferences.jsonl',''),('reader','Qwen4-source-verification/development-candidates.json',''),
      ('selection','Qwen4-decision-stage/teaching-candidates.json',''),('correction','Qwen4-self-correction/teacher-states.json','states'),
      ('initiative','Qwen4-initiative/teacher-states.json','states'),('adaptive','Qwen4-adaptive-verification/teaching-candidates.json','examples'),
      ('clarification','Qwen4-clarification-4060/teaching-states.json','states'),('discovery','Qwen4-tool-discovery/teaching.json','rows'),
      ('sensitivity','Qwen4-expert-stability/teacher-candidates.json','rows'),('edges','Qwen4-selective-answer/teacher-states.json','states'),
      ('recovery','Qwen4-evidence-recovery/teacher-states.json','points'),('role','Qwen4-action-study/development.json','families'),
      ('format','Qwen4-auto-format/development.json','cases'),('turns','Qwen4-turns/development.json','cases'),
      ('width','Qwen4-reasoning-width/development.json','projects'),('recent','Qwen4-daily-controls/teaching-state.json','single')]
    for k,p,key in specs:
        if p.endswith('jsonl'):rows=[json.loads(v)for v in(O/p).read_bytes().splitlines()if v.strip()]
        elif key=='single':rows=[read(O/p)]
        elif key:
            raw=read(O/p)[key];rows=list(raw.values())if type(raw)==dict else raw
        else:rows=read(O/p)
        assert all(type(x)==dict for x in rows),k
        yield k,p,'proposal',rows
def prior_check():
    seen=collections.defaultdict(set);out={}
    for k,p,role,rr in groups():
        out[k]=dict(file=p,n=len(rr),sha=sha(O/p.split('!')[0]))
        for r in rr:
            for v in messages(r):
                if clean(v):seen[clean(v)].add(k)
    z=read(SUITE/'inputs.json')
    exact=[];n=0
    for t in [*z['capability'].values(),*[x['prompts']for x in z['projects'].values()]]:
        for v in messages(t):
            n+=1
            if clean(v)in seen:exact.append(dict(case=clean(v),hit=sorted(seen[clean(v)])))
    assert not exact,exact
    return dict(sources=out,unique_prior_strings=len(seen),queried_prompts=n,exact_matches=exact,scope='Normalized user text where extractable in allowlisted historical and development sources. Full family isolation and review are separate checks. No sealed items.')
if __name__=='__main__':
    o=prior_check();save(RESULTS/'prior-audit.json',o)
    print('Prior sources',len(o['sources']),o['unique_prior_strings'],o['queried_prompts'],o['exact_matches'])
