"""A factorial history test. Hold weight bytes, loaded draft head and expert budget fixed."""
from paths17 import *
import cases17
SCHEDULE=['F1N','A0T','F0R','A1N','F0T','A1R','A0N','F1T','A0R','F0N','A1T','F1R']
def preamble(mode):
    texts=[
      'Print the positive integers from 1 through 600, separated by a comma and a space. No omissions. Start at 1.',
      'Print all squares of integers 1 through 400, separated by spaces, without explanation. Start with 1, 4, 9.'
    ]if mode in ('N','R') else [
      'Write a 750-word short story about a coastal museum volunteer restoring an antique record player. Use concrete imagery, dialogue, and no headings.',
      'Write an 800-word first-person travel essay detailing a rainy ferry trip to the outer islands. Use complete paragraphs, no lists.'
    ]
    return [dict(id='warm',messages=[dict(role='user',content='Reply with just the word Ready.')],limit=8)]+[dict(id='history'+str(j),messages=[dict(role='user',content=x)],limit=144)for j,x in enumerate(texts)]
def protocol():
    return freeze(OUT/'stability-plan.json',dict(scripts={k:sha(H/k)for k in ['lab17.py','server17.py','cases17.py','stability17.py']},
        patch=sha(OUT/'experiment.patch'),binary=sha(H/'experiment.exe'),cases=cases17.stability(),order=SCHEDULE,primers={k:preamble(k)for k in 'NTR'},
        settings='Original SC117 IQ4_XS, 135168 positions, Q8 KV, same read batch 2048, 8 CPU workers, no parked slots. Same 1600 MiB budget, fresh empty placement profile per process, draft head always loaded. F fixed expert placement or A adaptive, 1 drafting on or 0 forced off at the target decode call. N numerical background, T narrative background, R exact N repeat. The 24 targets are always in the same order, slot erased before every request. Warmup and the two 144-token primers are excluded from timing and grades. All valid trials retained. Report different actual lengths, non-identical initial masks and cache reuse failures.',
        questions='For each placement and draft mode, count byte disagreement and grade changes on N vs T, and N vs R. For each history and placement compare drafting off vs on. Compare F vs A within equal drafting and history. Report changes in placement, actual speculation and elapsed time. Same initial experts and erased text slots permit testing dependence on an earlier interaction without giving it to the model. No effect of a specific expert is identified. A single divergent response may change later cache state. Comparisons are linked.',
        controls='Eight cases selected from previous changes and eight remaining examples of the same kind, plus eight questions from this study. This sample is for sensitivity, not a new capability estimate. Primary grade requires a natural stop and the entire target after limited emphasis and whitespace normalization. The stream contains no user data.'))
def run():
    import lab17 as lab
    assert protocol()==sha(OUT/'stability-plan.json')
    with lab.st.reserve('stability')as root:
        for name in SCHEDULE:
            path=root/name
            if (OUT/(name+'.json')).exists():continue
            items=preamble(name[-1])+cases17.stability()
            with lab.serve(path,name[0]=='F',int(name[1]))as z:
                rr=[]
                for t in items:
                    a=z['call']('/api/stats')
                    r=lab.ask(z,t)
                    b=z['call']('/api/stats')
                    assert a['requests']+1==b['requests']
                    for k in ['experts','drafts']:
                        av=a.get(k)or[0,0];bv=b.get(k)or[0,0]
                        r[k]=[y-x for x,y in zip(av,bv)]
                    rr.append(r);save(path/'visible.json',rr)
            result=lab.logs(path,rr)
            save(OUT/(name+'.json'),result)
            print(name,'target seconds',round(sum(r['wall']for r in rr[3:]),2),'drafts',sum(r['drafts'][0]for r in rr),'masks',len(set(r['end']['slot_hash']for r in rr)),flush=True)
            assert bool(sum(r['drafts'][0]for r in rr))==bool(int(name[1]))
            if name[0]=='F':assert len({r[stage]['slot_hash']for r in rr for stage in ('before','ready','end')})==1
    print('Stability complete',now(),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(protocol())
