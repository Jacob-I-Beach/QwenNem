"""Save a scoped summary for the earlier decision-vs-final study, keeping the interrupted timing record."""
from paths16 import *
import legacy16 as old
def closeout():
    old.checks()
    scores,records=old.scope_results.scope_results()
    samples=[json.loads(x)for x in (old.S/'game-presence.jsonl').read_bytes().splitlines()if x.strip()]
    ids=[];counts={}
    for r in records:
        key=r['arm']+'/'+r['id']
        val=[x for x in samples if r['started_at']<=x['at']<=r['started_at']+r['seconds']]
        if r['arm']=='final':
            counts[key]=len(val)
            if any(v['instances']for v in val):ids.append(key)
        else:
            s=read(OUT/('legacy-'+r['arm']+'-monitor.json'))
            assert s['all_clear'] and s['samples']>1
    assert not ids
    save(old.T/'replay-game-check.json',dict(overlapping_replays=ids,earlier_presence_samples_by_case=counts,
        caveat='Earlier process sampling started after the first final-answer replay and partway through the second. No game observed in that partial coverage. The four resumed trials monitored ordinary inference and game presence every second across their active service windows. This does not prove an idle machine between samples.'))
    save(old.T/'replay-audit.json',dict(qualification=read(OUT/'prior-overlap.json'),review=read(OUT/'legacy-closeout.json'),game=read(old.T/'replay-game-check.json'),
        date='2026-12-13',limits='The two final-answer attempts ran on an earlier day. Control and decision attempts were resumed from the same hashes under independent fixture profiles. The separate interrupted control is excluded and remains recorded. These jobs were represented in the teaching data and are not transfer evidence.'))
    print('Audit recorded',counts)
if __name__=='__main__':closeout()
