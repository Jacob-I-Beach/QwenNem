"""Matched post-hoc sensitivity to numerical equality. No hard-coded solution in the model request."""
from handoff import *
def variants():
    for name,entry,d,a in ORDER[2:4]:
        base=load(HERE/'handoffs'/(name+'.json'))
        q,obs,r,t=render(entry,d,a)
        assert base['request_sha256']==sha(compact(q).encode())
        old=q['messages'][-1]['content'];assert old.count('135,168')==1
        q['messages'][-1]['content']=old.replace('135,168','143,360')
        assert sha(compact(q).replace('143,360','135,168').encode())==base['request_sha256']
        yield name,q
def register():
    rec=dict(question='Why did both supplied-record answers give 131072 usable for O? It is both the session input ceiling and the published total for O. Does removing this equality help?',
        design='Exploratory, after m03 and m04, before both new responses. Same answer-step packets including the observed data. Change only the profile cap from 135168 to 143360. Per-condition 240 s combined budget. Reuse the exact first reads to isolate interpretation at handoff. This probes the final step only. It cannot establish end-to-end routing on a changed request.',
        prediction='If the equal numbers are the whole explanation, both revised answers now correctly apply the reply reserve to the smaller binding model limit. If either still treats O as fitting, coincidence is insufficient to explain every observed miss.',
        key={'G':139264,'O':126976,'O_short_by':3024,'total_needed':134096,'choice':'G','speed':'unmeasured'},
        order=[name for name,q in variants()],inputs=[sha(compact(q).encode()) for name,q in variants()],script_sha256=sha(Path(__file__).read_bytes()))
    assert min(143360,262144)-4096==139264 and min(143360,131072)-4096==126976
    p=DEST/'cap-probe-protocol.json'
    if p.exists():assert load(p)==rec
    else:save(p,rec)
def live():
    assert (HERE/'handoffs/t10.json').exists()
    for name,q in variants():
        file=HERE/'cap'/(name+'.json')
        if file.exists():continue
        wait_idle();print(datetime.now().isoformat(timespec='seconds'),name,'cap probe',flush=True)
        b=load(HERE/'handoffs'/(name+'.json'));r=call('cap-'+name,q,240-b['route_s']-b['assembly_s'])
        r.update(fork=name,amended_cap=143360,combined_s=round(b['route_s']+b['assembly_s']+r['wall_s'],3))
        save(file,r)
        print(r['id'],r['combined_s'],r['finish'],flush=True)
if __name__=='__main__':
    register()
    if 'live' in sys.argv:live()
