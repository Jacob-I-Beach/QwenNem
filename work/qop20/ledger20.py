"""Normalize the development catalog without silently converting previous trials to fresh data."""
from paths20 import *
import collections,re,itertools
import references20 as refs,teacher20,validate20
def lines(rows):return b''.join(enc(r)+b'\n'for r in rows)
def save_lines(p,rows):p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(lines(rows))
def canonical(t):
    # Match the historical three-list accounting, then additionally include the schema in the next state key.
    if 'target'in t and 'messages'in t:return [t['messages'],t['target']]
    if 'labels'in t and 'messages'in t:return [t['messages'],t['labels'][0]]
    if 'messages'in t and t['messages'][-1].get('role')=='assistant':return [t['messages'][:-1],t['messages'][-1]]
    return t
def hint(k,v):
    if k in ['paired','contrast','decisions']:return v['project']
    if k=='field':return v['id'].split('--')[0]
    if k=='joint':return 'joint-'+v['kind']
    if k=='shared':return 'shared-'+v['family']
    if k in ('r1-train','r1-validation','sft-decision','sft-final'):return v['family']
    for q in ('family','project','pair_id','title','domain','group'):
        if v.get(q):return str(v[q])
    return None
def catalog():
    book=[];master={};facts={}
    for k,p,origin,rows in refs.groups():
        meta=dict(name=k,path=p,sha=sha(O/p.split('!')[0]),count=len(rows),origin=origin)
        master[k]=meta
        for i,row in enumerate(rows):
            stage='fit-input'if origin=='history'and row['split']in ('fit','train')else'validation-only'if origin=='history'else'prior-development'
            uid=str(row.get('id',row.get('key',row.get('source_run',f'{k}-{i}'))))
            pin=f'{k}:{i:04d}';hashrow=digest(enc(row));obj=canonical(row)
            f=hint(k,row)
            prompts=refs.messages(row)
            if k=='role':prompts=sum((refs.messages(case)for case in row['cases']),[])
            msgs=[refs.clean(q)for q in prompts if type(q)==str and refs.clean(q)]
            strategy='contrast'if k=='contrast'else'example'if isinstance(obj,list)else'state-or-bundle'
            book.append(dict(record_id=pin,original_id=uid,dataset=k,stage=stage,raw_split=row.get('split'),family_hint=f,
              source_index=i,row_sha256=hashrow,text_target_sha256=digest(enc(obj)),schema_aware_sha256=digest(enc([obj,row.get('tools')])),
              request_sha256=[digest(t.encode())for t in msgs],kind=strategy,human_vote=False,eligible=False))
            facts[pin]=row
    return book,master,facts
def report(book):
    grouped=collections.defaultdict(list)
    for x in book:grouped[x['stage']].append(x)
    groups={}
    for stage,rows in grouped.items():
        groups[stage]=dict(n=len(rows),unique_id_strings=len({v['original_id']for v in rows}),unique_content=len({v['text_target_sha256'] for v in rows}),unique_with_schema=len({v['schema_aware_sha256']for v in rows}))
    first=[x for x in grouped['fit-input']if x['dataset']not in ('shared','joint')]
    baseline=[len(first),len({x['original_id']for x in first}),len({x['text_target_sha256']for x in first})]
    assert baseline==[222,151,183],baseline
    assert len(grouped['fit-input'])==366
    refs={};overlap={}
    for label in ['row_sha256','text_target_sha256','schema_aware_sha256','request_sha256']:
        hashes=collections.defaultdict(list)
        for x in book:
            for y in (x[label]if label=='request_sha256'else[x[label]]):hashes[y].append(x['record_id'])
        refs[label]={k:v for k,v in hashes.items()if len(v)>1}
        left={y for x in grouped['fit-input']for y in (x[label]if label=='request_sha256'else[x[label]])}
        right={y for x in grouped['validation-only']for y in (x[label]if label=='request_sha256'else[x[label]])}
        overlap[label]=len(left&right)
    return dict(source_rows=len(book),by_role=groups,original_fits=baseline,validation_collisions=overlap,duplicate_groups={k:len(v)for k,v in refs.items()}),refs
def grams(text,n=5):
    v=re.findall(r'\w+',refs.clean(text))
    return {tuple(v[i:i+n])for i in range(len(v)-n+1)}
def audit(book,table,facts):
    src=read(SUITE/'inputs.json')
    eval_rows={k:[q['content']for q in m]for k,m in src['capability'].items()}
    for k,v in src['projects'].items():eval_rows[k]=v['prompts']+list(v['files'].values())+[x['text']for x in v.get('catalog',{}).get('pages',{}).values()]
    lg=read(SUITE/'long.json')
    eval_rows['L01']=[k[1]for k in lg['questions']]+[k[1]for k in lg['stamps']]
    # Near overlap is a triage signal, not a proof of independence.
    eval_index=[];byword=collections.defaultdict(set)
    for k,v in eval_rows.items():
        for q in v:
            item=(k,refs.clean(q),grams(q));idx=len(eval_index);eval_index.append(item)
            for g in item[2]:byword[g].add(idx)
    scans=[]
    def check(tag,text):
        v=refs.clean(text)
        if not v:return
        gs=grams(v);indices=set().union(*(byword[x] for x in gs)) if gs else {i for i,f in enumerate(eval_index)if f[1]==v}
        hits=[]
        for j in indices:
            k,t,q=eval_index[j];sim=len(q&gs)/max(1,len(q|gs));exact=v==t
            if exact or sim>=.16:hits.append(dict(case=k,exact=exact,score=sim))
        if hits:scans.append(dict(record=tag,hits=sorted(hits,key=lambda e:(e['case'],e['score']))))
    for row in book:
        obj=facts[row['record_id']];p=refs.messages(obj)
        if row['dataset']=='role':p=sum((refs.messages(x)for x in obj['cases']),[])
        for txt in p:check(row['record_id'],txt)
    for r in table:
        check('teacher/'+r['id'],r['input']['request'])
        check('teacher/'+r['id'],json.dumps(r['input']['state'],ensure_ascii=False))
    assert not any(x['record'].startswith('teacher/')for x in scans),scans[:5]
    return dict(evaluation_strings=len(eval_index),threshold=.16,method='Normalized exact text and Jaccard similarity over contiguous lowercase five-word shingles. Historical material uses extractable user fields, new examples also check serialized observations. Compare all short and project prompts, project files, source passages, archive questions and decisive records. Shared vocabulary, same skills or undetected paraphrases can remain.',flags=scans)
def make():
    book,meta,old=catalog();overview,groups=report(book)
    q=teacher20.build();verified=validate20.test(q)
    scan=audit(book,q,old)
    # A linked label is a new view of its source row. Preserve source identity and avoid doubling the weight.
    for t in q:
        k=t['source']['collection'];i=t['source']['pointer'];t['record_id']=f'{k}:{i:04d}'
        assert digest(enc(old[t['record_id']]))==t['source']['row_sha256']
    # The booking and shelf-label sources reuse an identical instruction. Keep both on the review side.
    held={'teach/booking','teach/undo-tempo','teach/shelf-label'}
    for t in q:t['split']='review-only'if t['family']in held else'development'
    ids=[x['id']for x in q];assert len({digest(enc(v['input']))for v in q})==len(ids)
    assert not {v['family']for v in q if v['split']=='development'}&{v['family']for v in q if v['split']=='review-only'}
    verified=validate20.test(q)
    save_lines(TEACH/'catalog.jsonl',book);save(TEACH/'sources.json',meta)
    save(TEACH/'duplicates.json',groups);save(TEACH/'overlap.json',scan)
    save_lines(TEACH/'decisions.jsonl',q);save(TEACH/'validation.json',verified)
    save_lines(TEACH/'history.jsonl',[dict(record_id=x['record_id'],source=old[x['record_id']])for x in book])
    policy='Choose one next move from reply, ask, read, verify, apply, withhold. Return a JSON object with action and either reply or operation. Inputs describe a recorded synthetic state. An operation is a proposal only.'
    view=[]
    for r in q:
        if r['split']!='development':continue
        view.append(dict(id=r['id'],family=r['family'],split=r['split'],messages=[dict(role='system',content=policy),dict(role='user',content=enc(r['input']).decode()),dict(role='assistant',content=enc(r['target']).decode())],supervise_roles=['assistant']))
    save_lines(TEACH/'proposals.jsonl',view)
    import link20
    graph=link20.connect(book,q)
    assert not graph['warnings'],graph['warnings']
    save(TEACH/'families.json',graph)
    out=dict(version='1.0.0',sources=len(meta),historical=overview,labels=len(q),families=len(set(t['family']for t in q)),development=len(view),held_for_review=len(q)-len(view),groups=sorted(held),
        moves=dict(collections.Counter(r['target']['action']for r in q)),human_votes=0,weight_updates=0,overlap_flags=len(scan['flags']),
        uploads=0,source_links=len({v['record_id']for v in q}),rules='All historical rows are reference only. New labels are Codex-authored development views of those states. No AI rating is a human vote. No direct export is authorized for production training without rechecking eligibility, family overlap, rights and native tool compatibility.')
    out['files']={p.name:sha(p)for p in sorted(TEACH.iterdir())if p.name in ['catalog.jsonl','history.jsonl','sources.json','decisions.jsonl','proposals.jsonl','duplicates.json','validation.json','overlap.json']}
    out['files']['families.json']=sha(TEACH/'families.json')
    for k in ['operation-replay.json','split-review.json']:
        if (TEACH/k).exists():out['files'][k]=sha(TEACH/k)
    save(TEACH/'manifest.json',out);return out
if __name__=='__main__':
    v=make();print({k:v[k]for k in ['sources','historical','labels','families','development','held_for_review','moves','overlap_flags']})
