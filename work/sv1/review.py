"""Independent checks on archived actions, scope, time and selected text claims. Human-readable interpretation is in report.md."""
from collect import compare
from handoff import *
def audit():
    rows,active,other=compare()
    by_id={r['id']:r for r in rows+active}
    assert all(not r['asked'] and not r['changed'] for r in rows)
    assert all(r['state_native']=='cancelled' and r['wall_s']>=240 and not r['final'] for r in rows[:4])
    assert [r['source_opens'] for r in rows[4:]]==[0,0,1,2,1,1]
    scores=[]
    for r in rows+active:
        flag=r['state_native']=='completed' and r['wall_s']<=240
        checks={}
        if r['family'] in ('tray','flip'):
            # Necessary text checks only. Review mapping, uncertainty, action and scope in the complete answer.
            answer=r['final'].replace('**','')
            checks.update(pick=bool(re.search('Reserve Kite S',answer,re.I)),
                dimensions=all(str(n) in answer for n in [220,298,72,45 if r['family']=='tray' else 100]),
                weight='1.1 kg' in answer,feed='feed' in answer.lower(),
                uncertainty=bool(re.search("unknown|don't know|no timing",answer,re.I)),
                changed_eligibility=r['family']!='flip' or 'both' in answer.lower(),
                citation=bool(re.search(r'\bT\b',answer)))
            assert all(checks.values()) and flag
        scores.append({'id':r['id'],'ended_in_time':flag,'not_rescued':not r['asked'],'clean_files':not r['changed'],
            'checks':checks,'effort':sorted(set(t['effort'] for t in r['requests'] if t.get('effort'))),
            'full_passage_calls_reproduced':sum(t.get('verified_source_return',False) for t in r['tools'] if t['name']=='read_source')})
    assert len({r['normalized_initial_sha256'] for r in rows[6:]})==1
    assert not any(x['completed'] for x in other if x['mode']=='sampling')
    assert all('<tool_call>' in x['answer'] and not x['proposed'] for x in other if x['mode']=='evidence')
    handoffs=[]
    for ident,entry,d,arm in ORDER:
        file=HERE/'handoffs'/(ident+'.json')
        if not file.exists():continue
        obj=load(file);req,obs,route,overhead=render(entry,d,arm)
        assert obj['request_sha256']==sha(compact(req).encode()) and obj['observations']==obs and route==obj['route_s']
        assert abs(obj['combined_s']-obj['wall_s']-route-obj['assembly_s'])<.001
        m,n=numeric(obj)
        assert len(m)==1
        if n:
            assert n==1
            nxt=min((load(f) for f in (HERE/'handoffs').glob('*.json') if load(f)['submitted']>obj['submitted']),key=lambda r:r['submitted'])
            tail=obj['calls'][0]['at_end']
            assert nxt['submitted']>=tail and int(nxt['submitted'])==int(tail)
            nx=numeric(nxt)[0][0]
            ledger=[json.loads(l) for l in (TOOLS.parent/'state/usage.json').read_text().splitlines() if l.strip()]
            frame=[t for t in ledger if obj['submitted']-1<=t['at']<obj['submitted']+obj['wall_s']]
            assert len(frame)==2 and frame[1]['at']==int(nxt['submitted'])
            assert all(frame[1][k]==nx[k] for k in ['completion_tokens','prompt_tokens','cached_tokens','decode_ms','prefill_ms'])
        obj.pop('calls');obj['requests']=m;obj['adjacent_start_in_same_second']=n;obj['other_engine_records']=0
        handoffs.append(obj)
    handoffs.sort(key=lambda r:r['id'])
    if handoffs:save(DEST/'handoffs.json',handoffs)
    print('Secondary synthesis checks',len(handoffs))
    data={'method':'The pass decision is a separate reading of each response against the frozen protocol. These mechanical checks verify timestamps, source replay, coverage and necessary strings only. All per-trial raw packets and settings stay local. Native attempts used isolated project sandboxes. Direct forks executed no proposed tool calls, except explicit archival handling in the separate handoff test.',
      'original':len(rows),'delivery_s':sum(r['wall_s'] for r in rows),'primary_requests':sum(len(r['requests']) for r in rows),
      'primary_tokens_generated':sum(r['generated'] for r in rows),'native_reruns':len(active),'diagnostic_queries':len(other),
      'handoff_final_queries':len(handoffs),'tracker':'Every paired set had equal initial request bytes after replacing only the temporary project path. Responses were never copied across native attempts.',
      'review':scores,'unique_engine_requests':sum(len(r['requests']) for r in rows+active+other+handoffs),
      'engine_generation_tokens':sum(t['completion_tokens'] for r in rows+active+other+handoffs for t in r['requests']),
      'native_cuts':sum(1 for r in rows for t in r['requests'] if t['finish']=='cut'),
      'first_request_wall_s_model_trials':round(sum(r['requests'][0]['end_s']-r['requests'][0]['sent_s'] for r in rows[:4]),3)}
    save(DEST/'checks.json',data)
if __name__=='__main__':audit()
