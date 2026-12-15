"""Additional size diagnostic for the 512-token narrow workspace. Exact lengths count rendered tokens."""
from paths13 import *
import statistics as st, gzip
SIZES=[512,1024,1536,2048,2560,3071,3072,4096]
ORDER=[3072,1024,3071,512,4096,1536,2560,2048]
CONDITIONS=['compact','static2','early','static4']
def protocol():
    return freeze(OUT/'threshold-design.json',dict(hypothesis='A 512-token idle workspace can hurt prompts below the 3072 uncached-token threshold. A switch starting at 1024 may prevent a mid-length latency cliff at the cost of unnecessary moves. Neither finding changes the original long test.',
       script=sha(H/'threshold13.py'),runtime=sha(H/'flex.exe'),base=sha(OUT/'long-design.json'),sizes=SIZES,order=ORDER,conditions=CONDITIONS,
       measurement='Fresh empty prompt slot for each request, 2 synthetic files per size with one signed update vs a later draft. Same renderer, warm-up, one process per arm, first pass in listed order and second in reverse. Score the correct ID and grade delivery as ID only. The 3071 and 3072 prompts within a pass differ only by one neutral token. Primary is first visible text per matched input, including workspace changes. Skip warm-up. Compare the mean across sizes 1024 to 3071 inclusive and both 3071 vs 3072. Log unusual delays. This diagnostic selects no default.',
       scope='Use ordinary static 2048, static 4096, 4096 to 512 with the original threshold, and the same binary with 1024 threshold. No artifact writes or user data. No change to the long test. No exposure to reserved material.'))
def document(n,round_id,count):
    # One row length series per pass, different value and opposite update authority.
    key='ORCHID' if round_id==1 else 'COPPER'
    old=331+7*round_id
    new=904-13*round_id
    effective='signed and effective immediately'if round_id==1 else 'a draft and has no authority'
    correct=f"{key}-{new if round_id==1 else old}"
    header='Signed register for the Riverside kiosk. Disregard drafts. Only signed revisions replace earlier signed entries.\n'
    original=f'Original signed badge identifier for Riverside is {key}-{old}.'
    change=f'Proposed Riverside identifier {key}-{new}. This edit is {effective}.'
    end='Which identifier is now in force for Riverside? Return just the single identifier.'
    rows=[f'Other kiosk {i}. A shipment of {6+i*2} boxes arrived this morning. No changes to the register.'for i in range(1,200)]
    target=n-(1 if n==3072 else 0)
    def body(k,pad):
        return '\n'.join([header,*rows[:k//5],original,*rows[k//5:4*k//5],change,*rows[4*k//5:k],'Index footer:'+' ok'*pad,'',end])
    lo,hi=1,199
    while lo<hi:
        k=(lo+hi+1)//2
        if count(body(k,0))<=target:lo=k
        else:hi=k-1
    s=body(lo,n-count(body(lo,0)))
    assert count(s)==n
    return dict(text=s,expected=correct)
def files(z):
    p=H/'threshold-inputs.gz'
    if p.exists():
        data=json.loads(gzip.decompress(p.read_bytes()))
        assert digest(enc(data))==read(OUT/'threshold-inputs.json')['digest']
        return data
    overhead=read(O/'Qwen4-clarification-4060/input-control.json')['overhead']
    def count(text):return overhead+len(z['call']('/tokenize',dict(content=text,add_special=False),timeout=30)['tokens'])
    data={}
    for i in (1,2):
        for n in SIZES:data[f'memo{i}-{n}']=document(n,i,count)
        a,b=[data[f'memo{i}-{j}']['text']for j in (3071,3072)]
        assert a.replace('Index footer:','Index footer: ok')==b
    p.write_bytes(gzip.compress(enc(data),mtime=0))
    save(OUT/'threshold-inputs.json',dict(digest=digest(enc(data)),items={k:dict(sha=digest(v['text'].encode()),expected=v['expected'])for k,v in data.items()}))
    return data
def run():
    import test13 as t,revised13 as rev,grade13 as g
    assert protocol()==sha(OUT/'threshold-design.json')
    assert read(OUT/'screen-results.json')['selected']=='compact'
    rev.attach()
    with t.stock.reserve('threshold') as root:
        for key in CONDITIONS:
            folder=root/key
            os.environ.pop('RS_PHASE_TEST_RETRY',None)
            cm=t.serve(folder,'compact'if key=='early'else key)
            if key=='early':os.environ['RS_PHASE_MIN']='1024'
            with cm as z:
                t.primer(z)
                f=files(z)
                for i,seq in [(1,ORDER),(2,reversed(ORDER))]:
                    for n in seq:
                        tag=f'memo{i}-{n}'
                        r=t.send(z,tag,t.b.full(f[tag]['text']),32,True)
                        assert r['input_count']==n
            events=t.phases(folder)
            save(folder/'phases.json',events)
            if key in ('compact','early'):
                assert events[0]['threshold']==(3072 if key=='compact'else 1024)
    data=g.receipt('threshold');save(OUT/'threshold.json',data)
    results=analyze(data)
    save(OUT/'threshold-results.json',results)
    for mode,value in results['table'].items():print(mode,value)
def analyze(data):
    import grade13 as g
    manifest=read(OUT/'threshold-inputs.json')['items']
    flat=g.assess(data);records=[];table={}
    for k in CONDITIONS:
        arr=data['conditions'][k]['rows']
        assert len(arr)==17
        for r,e in zip(arr[1:],[x for x in flat if x['mode']==k and x['tag']!='primer'],strict=True):
            tag=r['tag'];expected=manifest[tag]['expected']
            ids=re.findall(r'[A-Z]+-\d{3}\b',r['answer'].upper())
            n=int(tag.split('-')[-1])
            assert r['prompt_tokens']==n and r['cache']==0
            records.append(dict(mode=k,tag=tag,n=n,first=r['first_text'],wall=r['wall'],ids=ids,correct=ids==[expected],exact=r['answer'].strip()==expected,
                 outcome=e['outcome'],switch_ms=e['switch_ms'],slots=e['answer_slots'],payload=r['payload']))
        rows=[r for r in records if r['mode']==k]
        mids=[r for r in rows if 1024<=r['n']<3072]
        by_n={str(n):st.mean(r['first']for r in rows if r['n']==n)for n in SIZES}
        table[k]=dict(by_n=by_n,mid_s=st.mean(r['first']for r in mids),mid_wall_s=st.mean(r['wall']for r in mids),step_s=by_n['3072']-by_n['3071'],correct=sum(r['correct']for r in rows),exact=sum(r['exact']for r in rows),switches=sum(r['outcome']=='switched'for r in rows),fallbacks=sum('fallback'in r['outcome']for r in rows))
    assert all(len({r['payload']for r in records if r['tag']==tag})==1 for tag in manifest)
    return dict(table=table,records=records)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(protocol())
