"""Conservative provenance graph. Source hints are not a certificate of independent tasks."""
from paths20 import *
import collections,re
def readrows(path):return [json.loads(x)for x in path.read_bytes().splitlines()]
def connect(book,decisions):
    names={z['record_id']:z['record_id']for z in book};seen={};reasons=collections.Counter()
    def root(a):
        while names[a]!=a:
            names[a]=names[names[a]];a=names[a]
        return a
    def bind(id,key,y):
        if not y:return
        ref=seen.setdefault((key,y),id)
        a=root(id);b=root(ref)
        if a!=b:
            reasons[key]+=1;names[max(a,b)]=min(a,b)
    for z in book:
        k=z['record_id'];group=z['dataset'];hint=z['family_hint']
        # Canonical content includes both messages and target. A repeated user string is a conservative edge only.
        bind(k,'exact-content',z['text_target_sha256'])
        if group in ('r1-train','r1-validation','sft-decision','sft-final','paired','decisions','contrast'):
            bind(k,'case-id',z['original_id'].removesuffix('-decision'))
        if hint:
            project=hint.removeprefix('observed/')
            bind(k,'provided-family',project)
        for h in z['request_sha256']:bind(k,'same-request',h)
    for z in decisions:bind(z['record_id'],'new-teacher-family',z['family'])
    groups=collections.defaultdict(list)
    for z in book:groups[root(z['record_id'])].append(z)
    state={a['record_id']:a for a in decisions}
    combined=[];warn=[]
    for r,v in groups.items():
        ids=sorted(y['record_id']for y in v);stages=sorted(set(y['stage']for y in v));sources=sorted(set(y['dataset']for y in v))
        lab=[state[j]for j in ids if j in state]
        tags=sorted(set(z['split']for z in lab))
        use='blocked historical only'
        if lab:
            use='review linkage'if len(tags)>1 else tags[0]
            if len(tags)>1:warn.append(dict(reason='crosses the authored review split via coarse links',ids=[x['id']for x in lab]))
            if 'fit-input'in stages:warn.append(dict(reason='component contains a past fitting record',ids=[x['id']for x in lab]))
        combined.append(dict(group=digest(enc(ids))[:20],ids=ids,count=len(ids),origins=sources,stages=stages,teacher_ids=[x['id']for x in lab],authored_split=tags,recommendation=use))
    combined.sort(key=lambda x:(-x['count'],x['group']))
    assert sum(x['count']for x in combined)==len(book)
    return dict(components=combined,links=dict(reasons),warnings=warn,mixed_historical_partitions=sum('fit-input'in g['stages']and 'validation-only'in g['stages']for g in combined),
        interpretation='Conservative graph groups source families, repeated identifiers, exact canonical text-and-target records, repeated normalized user strings and curated teacher families. A boilerplate request may join different projects. Distinct components are not guaranteed independent. Original partitions are historical. Nothing is reassigned to training.')
if __name__=='__main__':
    out=connect(readrows(TEACH/'catalog.jsonl'),readrows(TEACH/'decisions.jsonl'))
    print(len(out['components']),out['links'],out['warnings'],out['mixed_historical_partitions'])
    save(TEACH/'families.json',out)
