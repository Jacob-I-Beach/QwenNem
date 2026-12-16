"""Preregister the transfer questions, matched weight conditions and comparison before the optimizer runs."""
from tasks28 import *
def dataset():
    rows={};domain=None
    for line in (H/'decisions28.txt').read_text('utf8').splitlines():
        if '|'not in line:domain=line;continue
        name,field,a,b,u,v=line.split('|')
        i=len(rows);code=(i*3+i//8*5)%8
        values=[a,b];j=code%2
        c=dict(id=f'{i:02d}',topic=domain,subject=name,field=field,values=values,target=j,prompts=[u,v],
            records=[f'{name} · Project folder. Our recorded {field}: {a}.',f'{name} · Published notice. The current public {field}: {b}.'],
            tools=tools(bool(code&2)),correct_last=bool(code&4),switch=code in (1,6))
        assert a not in b and b not in a
        rows[c['id']]=c
    assert len(rows)==len(set(x['subject']for x in rows.values()))==64
    assert not set(c['subject']for c in rows.values())&({c['subject']for c in bank('lessons28.txt').values()}|{c['subject']for c in read(OLD/'exam.json')['cards'].values()})
    assert all(len([c for c in rows.values()if c['topic']==domain and c['target']==t])==4 for domain in {v['topic']for v in rows.values()}for t in [0,1])
    return rows
def contrast():
    from runtime28 import st
    z=read(H/'training.json')['rows'];metadata=read(OUT/'training.json')['rows']
    texts=base26.load(RUN/'training-states/train/index.jsonl')
    bank0=cases();values={}
    for r,v,c in zip(z,metadata,texts,strict=True):
        k=v['id']
        if k not in bank0:continue
        q=bank0[k];other=q['item']['values'][1-q['target']]
        rival=st.api(st.PUBLIC,'/tokenize',dict(content=other,add_special=False))['tokens']+[248046]
        a,b=c['spans'][-1];right=c['tokens'][a:b]
        i=next(j for j,(x,y)in enumerate(zip(right,rival)) if x!=y)
        values[k]=dict(position=a+i-1,label=right[i],foil=rival[i])
    assert len(values)==80
    return values
def create():
    data=dataset();ids=list(data)
    rng=random.Random(222818);rng.shuffle(ids)
    control=read(OLD/'exam.json')['retention']
    freeze(OUT/'test-inputs.json',dict(subjects=data,retention=control))
    data0=contrast();freeze(OUT/'training-contrasts.json',dict(contrasts=data0))
    plan=dict(subjects=sha(OUT/'test-inputs.json'),course=sha(OUT/'training.json'),contrast=sha(OUT/'training-contrasts.json'),
       initial=sha(OLD/'exports/complete.json'),engine=sha(OUT/'r4-build.json'),model=sha(H/'depth28.py'),source=sha(H/'design28.py'),
       cohorts=[dict(subjects=ids[i::3],arms=(['r3','upper','r4']*2)[i:i+3])for i in range(3)],
       policy='R3 remains the no-update reference. R4 adds a rank-8 residual in 15 projections across blocks 36 to 39. Upper learns only nine projections across blocks 38 and 39. Same mixed-precision execution, R3 prefix, training targets, objective and shuffles. Weight arm selection by development only. Compare combined changes against R3 and narrower training under the same experimental parser.',
       primary='Given two valid search receipts in opposite orders, correctly deliver the requested value immediately on both orders with tools still available. One result per new subject, 64 total. No coaching, role switch, truncation repair or generation prefix at test time. A new call when the answer is already present misses the immediate-handoff measure. Track recovered answers separately. Report paired gains, losses, bootstrap ranges and exact McNemar for R4 vs R3.',
       secondary='64 live lookups with no supplied record. One user change on 16 of those sessions. 16 exposed unrelated retention tasks. Strict graded on the natural finish, value alone after decoration, correct receipt and 60 s per request, at most 3 calls of up to 96 tokens. Direct setting, fixed placement, MTP1, 4096 MiB parking. Three batches rotate arm order. High-effort streaming and synthetic parser tests separate. No user data sent to teachers, no release reserve or automatic deployment.')
    return freeze(OUT/'design.json',plan)
if __name__=='__main__':print(create())
