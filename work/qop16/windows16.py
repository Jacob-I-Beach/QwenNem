"""Query only the local counters needed to qualify historical concurrent use."""
from paths16 import *
def reconcile():
    area=H.parent/'qwen4-supervision'
    rows=[]
    with (APP/'state/usage.json').open('rb')as f:
        for line in f:
            if not line.strip():continue
            raw=json.loads(line)
            rows.append((int(raw['at']),float(raw['prefill_ms']+raw['decode_ms'])/1000))
    body=(SRC/'src/main.rs').read_text('utf8')
    assert 'let created = SystemTime::now().duration_since(SystemTime::UNIX_EPOCH)?.as_secs()'in body and 'let mut last = serve::Last { at: created'in body
    def window(p):
        v=read(p);start=v['started_at'];end=start+v['seconds']
        return dict(id=p.stem,span_s=v['seconds'],overlap=sum(t<=end and t+d+1>=start for t,d in rows),
             prior_gap_s=round(start-max(t+d+1 for t,d in rows if t<start),2),next_gap_s=round(min(t for t,d in rows if t>=start)-end,2))
    scope=[window(p)for p in sorted((area/'scope-rehearsal/final').glob('*.json'))]
    blocks=[]
    for path in sorted((area/'servers').glob('block-*/usage.jsonl')):
        times=[(v['at'],(v['prefill_ms']+v['decode_ms'])/1000)for q in path.read_bytes().splitlines()if q.strip()for v in [json.loads(q)]]
        begin=min(t for t,_ in times);last=max(t+1+d for t,d in times)
        blocks.append(dict(block=path.parent.name,recorded_calls=len(times),possible_overlap=sum(t<=last and t+d+1>=begin for t,d in rows)))
    info=dict(previous_finals=scope,earlier_server_blocks=blocks,
        method='Timestamp is assigned at request creation in the pinned server. Count intersection with logged prefill plus decode seconds, allowing one second for integer timestamps. This cannot exclude unlogged GPU activity, process startup, queueing or a change in other resources. Preserve the earlier interrupted run as invalid. Other arms of the old optional replay are not part of this test.')
    save(OUT/'prior-overlap.json',info)
    print(info)
if __name__=='__main__':reconcile()
