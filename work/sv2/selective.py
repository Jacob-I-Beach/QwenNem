"""Post-hoc bound: subtract only the observed final-stage model interval for certified drafts."""
import time
from score import secondary, assess,save,OUT,clean,flag,SECOND
raw,rows=secondary()
held=[]
for r,a in zip(raw,rows,strict=True):
    f=r['flags'];early=f.get('early_draft')
    start=time.perf_counter()
    proof=assess(r['trial']['prompt'],r['trace'],early or '')
    took=(time.perf_counter()-start)
    finish_steps=[c for c in r['calls'] if c['phase']=='finish']
    accept=proof['status']=='supported' and len(finish_steps)==1 and bool(early)
    saved=max(0,min(finish_steps[0]['end_s'],r['wall_s'])-finish_steps[0]['start_s']) if accept else 0
    if accept:assert flag(a['job'],proof['answer']) and a['source_coverage']
    held.append(dict(id=r['id'],accept_early=accept,early_header_correct=flag(a['job'],early or ''),observed_s=r['wall_s'],
        final_call_s_avoided=round(saved,4),checker_s=took,estimated_s=round(r['wall_s']-saved+took,4),checked=proof))
total=sum(x['observed_s'] for x in held);pred=sum(x['estimated_s']for x in held)
meta={'branches':len(held),'early_certified':sum(x['accept_early'] for x in held),'actual_sum':round(total,3),'hypothetical_sum':round(pred,3),'fraction_avoided':round(1-pred/total,4) if total else None,
      'method':'Post-hoc conditional replay on the same drafts. Use the supported candidate and render its proof directly when the full visible count ticket and a unique validated answer are present. Otherwise retain the observed continuation, including any timeout. Subtract only the observed time inside omitted final requests and charge CPU check time. No future answer or grade guides this choice. Assumes identical cache, overhead and unrelated work. These cases informed development. Requires a fresh live test.'}
print(meta)
print([(x['id'],x['accept_early'],x['early_header_correct'])for x in held])
if len(held)==12:save(OUT/'selective-replay.json',dict(summary=meta,decisions=held))
