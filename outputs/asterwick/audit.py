"""Recalculate old results and exposed follow-ups without running an LLM."""
import json
import sys
from pathlib import Path
from collections import Counter, defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import BASE, read, check, sha, correct_trace, counts, exact_rows, SEEDS

STUDIO = BASE.parent/'studio-engine-kit'


def d3():
    selected = ('base','frozen','varied')
    groups = defaultdict(list)
    jobs = defaultdict(list)
    criteria = ('core','supported','contract','route','stop','on_time')
    for r in read(STUDIO/'d3/responses.json'):
        if r['effort']!='high' or r['order']!='0123' or r['arm'] not in selected:
            continue
        check(r['passed']==all(r[k] for k in criteria), 'D3 scoring changed')
        groups[r['arm']].append(r)
        jobs[r['id']].append(r)
    check(len(jobs)==32 and all(len(v)==3 and set(t['arm'] for t in v)==set(selected)
          for v in jobs.values()),'unpaired')
    def count(group, omit):
        return sum(all(r[k] for k in criteria if k not in omit) for r in group)
    rows = {}
    for k in selected:
        v=groups[k]
        rows[k]=dict(n=len(v),core=sum(t['core']for t in v),passed=count(v,()),
          no_clock=count(v,('on_time',)), actual_within=sum(t['on_time'] for t in v),
          contract_only=count(v,('contract',))-count(v,()),
          route_only=count(v,('route',))-count(v,()),
          no_route_or_contract=count(v,('route','contract')),
          length=sum(t['usage'][-1]['finish']=='length' for t in v))
    shared = sorted(key for key,v in jobs.items() if all(not e['route'] and not e['needed']
                                                         and e['read'] for e in v))
    return dict(arms=rows, common_reads=shared,union=sum(any(e['passed'] for e in v)for v in jobs.values()),
                at_least_one_core=sum(any(e['core'] for e in v)for v in jobs.values()),
                never=sorted(key for key,v in jobs.items() if not any(e['passed']for e in v)))


def memory():
    jobs={r['name']:r for r in read(STUDIO/'runtime-phase6/runtime.json')}
    out={}
    for row in read(BASE/'samples.json'):
        key=row['run']
        d=jobs[key]
        samples=row['samples']
        check(all(0<m<=8192 and b>a for (a,m),(b,_) in zip(samples,samples[1:])), 'telemetry')
        check(sum(x['wall_ms'] for x in d['records'])==d['elapsed_ms'],'clock')
        end=d['launch']['seconds']+d['records'][0]['wall_ms']/1000
        # Separate windows by estimated first completion. Also drop a sample width either side.
        before=max(v for t,v in samples if t<end)
        after=max(v for t,v in samples if t>=end)
        check(max(before,after)==d['peak_gpu_mib'],'wrong trace')
        time=max(samples,key=lambda s:s[1])[0]
        out[key]=dict(samples=len(samples),first_end_s=round(end,3),peak_s=time,first=before,
                      later=after, later_excl_boundary=max(v for t,v in samples if t>=end+3.3),
                      rebuild=row['pool_rows'],elapsed_ms=d['elapsed_ms'],
                      return_read_ms=sum(r['read_ms'] for r in d['records'][2::2]))
    deltas=[]
    for a,b in [('installed12','guarded12'),('control','protected'),('native','shorter')]:
        check([r['request']for r in jobs[a]['records']]==[r['request']for r in jobs[b]['records']],a)
        check(all(jobs[k]['exact']==5 for k in (a,b)),'unverified jobs')
        m,n=out[a],out[b]
        gain=m['elapsed_ms']-n['elapsed_ms']
        deltas.append(dict(pair=[a,b], earlier_ms=m['elapsed_ms'], checked_ms=n['elapsed_ms'],
            saved_ms=gain, saved_read_ms=m['return_read_ms']-n['return_read_ms'],
            keep_90pct_ms=m['elapsed_ms']-0.9*gain,
            peak_diff=int(jobs[b]['peak_gpu_mib']-jobs[a]['peak_gpu_mib']),
            later_diff=n['later']-m['later']))
    return dict(runs=out,pairs=deltas)


def older():
    data=read(STUDIO/'cross-app/vision.json')
    a=data['lend-inspection']
    b=data['lend-fork']
    check(a['source']==b['source'],'mismatched source')
    check(all(x['correct'] for v in (a,b)for x in v['requests']),'answer')
    size=b['marks'][0]['bytes']
    both=2*size
    alloc=read(STUDIO/'portable-profiles/allocation.json')
    check(all(not x['completed'] for x in alloc),'startup tests')
    return dict(rows=b['marks'][0]['rows'],each_bytes=size,space_under_4gib_if_two=4*2**30-both,
        declines=[dict(free=free,short_bytes=need-free,one_removed_slack=free+size-need)
            for t,need,free in b['declined']],
        evictions=b['evictions'],
        wall={k:[v['wall'] for v in data[k]['requests']]for k in ['lend-inspection','lend-fork']},
        inkling_startup_slots={str(r['temporary_rows']):sum(r['observed_slots']) for r in alloc})


def probe():
    tested=read(BASE/'probe-results.json')
    reference=read(BASE/'predictions.json')
    check(tested['registered']==sha(BASE/'followup.md') and tested['source']==sha(BASE/'probe.py')
          and tested['parent']==sha(BASE/'predictions.json'),'probe revision')
    sequences=[correct_trace(n) for n in range(1,9)]
    out={}
    for label in ('final','steps','cycle'):
        runs=[r for r in tested['lengths'] if r['recipe']==label]
        check([r['seed'] for r in runs]==SEEDS,'missing run')
        stats=[]
        for r in runs:
            trace=r['traces']
            check(len(trace)==8,'depths')
            if label!='cycle':
                orig=next(x for x in reference['recurrence'] if x['objective']==label and x['seed']==r['seed'])
                check(orig['normal']==trace[6] and orig['train']==trace[3],'refit mismatch')
            stats.append([counts(pred,key)[0] for pred,key in zip(trace,sequences)])
        out[label]=dict(correct=stats,pct=[round(100*sum(row)/(len(SEEDS)*len(k)),3)
            for row,k in zip(zip(*stats),sequences)])
    targets=exact_rows()[1]
    reports={}
    for kind in ('float32','binary'):
        sent=tested['packets'][kind]
        check(len(sent)==len(SEEDS),'packet seed count')
        rebuilt=[''.join(str((v>>d)&3)for v in bytes(packet)for d in (6,4,2,0)) for packet in sent]
        check(rebuilt==[r['paired']for r in reference['communication'][kind]['trials']], 'packet')
        # Each of the four non-pivot senders has three different non-pivot receivers.
        reports[kind]=[sum(counts(msg,targets)[i]*3 for msg in rebuilt[1:]) for i in range(2)]
    return dict(by_length=out,semantic=reports)


def audit():
    return dict(d3=d3(),memory=memory(),earlier=older(),control=probe())


if __name__=='__main__':
    print(json.dumps(audit(),indent=1))
