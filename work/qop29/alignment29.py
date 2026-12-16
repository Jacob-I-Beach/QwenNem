"""Inspect prefix fidelity after seeing unequal later API-body hashes. Does not change the attribution rule."""
from base29 import *
from mask29 import display
def compare():
    tasks=read(OUT/'paired.json');blocks=read(OUT/'paired-plan.json')['blocks']
    out={}
    for j,block in enumerate(blocks):
        windows={}
        for condition in ['on','off']:
            ledger=read(RUN/'paired'/(condition+str(j))/'reconciled.json')
            shift=0
            for key in block['ids']:
                sessions=read(H/'control'/condition/(key+'C.json'))['events']
                rows=[v for turn in sessions for v in turn['calls']]
                n=len(rows)
                assert [v['engine']for v in rows]==ledger['usage'][shift:shift+n]
                decisions=[index for index,c in enumerate(rows)if c['phase']=='ordinary']
                fingerprints=[z['logits']['digest']for z in ledger['records'][shift:shift+n]]
                windows[key,condition]=(decisions,fingerprints,display([y for turn in sessions for y in turn['trace']]))
                shift+=n
            assert shift==len(ledger['usage'])
        for key in block['ids']:
            pivot=tasks[key]['trigger'];a,b=[windows[key,c]for c in ['off','on']]
            limits=[x[0][pivot]if pivot is not None and len(x[0])>pivot else len(x[1])for x in (a,b)]
            before=[x[1][:n]for x,n in zip((a,b),limits)]
            same=0
            for p,q in zip(a[2],b[2]):
                if p!=q:break
                same+=1
            out[key]=dict(first_body_equal=tasks[key]['first_equal'],trigger=pivot,raw_prior_equal=tasks[key]['prior_equal'],
                engine_before=before,equal_engine_fingerprints=before[0]==before[1],equal_displayed_events_through=same)
    save(OUT/'alignment.json',out)
    for k,v in out.items():print(k,v['first_body_equal'],v['trigger'],v['raw_prior_equal'],len(v['engine_before'][0]),v['equal_engine_fingerprints'],v['equal_displayed_events_through'])
if __name__=='__main__':compare()
