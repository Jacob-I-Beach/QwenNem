"""Per-agent accounting and matched-candidate summaries. Frozen machine labels stay alongside AI review."""
from paths20 import *
import capscore20,grade20,collections,math,itertools,random
def fixtures():
    i=read(SUITE/'inputs.json');k=read(SUITE/'keys.json')
    return {key:dict(v,task=i['projects'][key])for key,v in k['projects'].items()}
def project(d,result,run_checks=True):
    bank=fixtures();rows={};proofs={}
    plan=read(SUITE/'protocol.json')
    check_file=result/'behavior-checks.json'
    for block in range(2):
        data=read(d/f'agent-{block}.json');q=data['usage'];rec=data['records'];at=0
        assert data['tags']==plan['order'][block*24:block*24+24]
        for tag in data['tags']:
            v=data['events'][tag];case=bank[tag]
            assert v['ticket']==tag and v['live'] and not v['game']and not v['errors']
            assert v['initial']=={k:digest(b.encode())for k,b in case['task']['files'].items()} or v['initial']=={k.replace('/','\\'):digest(b.encode())for k,b in case['task']['files'].items()},(tag,v['initial'])
            turns=v['events']
            if case['key']['code']:
                proofs[tag]=grade20.hidden(case,v)if run_checks else read(check_file)[tag]
            scores=grade20.score(case,v,proofs.get(tag))
            calls=[x for e in turns for x in e['calls']]
            assert calls and all(len(e['calls'])==e['engine_events']for e in turns)
            assert all(x['effort']=='xhigh'for x in calls if x['phase']=='ordinary')
            ledger=q[at:at+len(calls)];ev=rec[at:at+len(calls)]
            for j,(c,t,a)in enumerate(zip(calls,ledger,ev,strict=True)):
                assert t==c['engine']and a['reset']['reset']==(data['config']['policy']['reset']and j==0)
                if c['usage']:assert all(t[b]==c['usage'][b]for b in ['completion_tokens','prompt_tokens'])
                else:assert t['finish']=='cut'
            rt=[z for i,z in enumerate(ledger)if i>0 and calls[i-1]['phase']=='auxiliary'and calls[i]['phase']=='ordinary']
            scores.update(block=block,offset=at,pair=tag[:2],turns=len(turns),model_calls=len(calls),tool_count=len(scores['tools']),n=len(ledger),
                input_tokens=sum(o['prompt_tokens']for o in ledger),output_tokens=sum(o['completion_tokens']for o in ledger),cached=sum(o['cached_tokens']for o in ledger),
                prefill_s=sum(o['prefill_ms']for o in ledger)*.001,decode_s=sum(o['decode_ms']for o in ledger)*.001,
                first_prompt=calls[0]['sha256'],first_schema=calls[0]['schema'],first_n=ledger[0]['prompt_tokens'],first_reuse=ledger[0]['cached_tokens'],
                first_placement=ev[0]['before']['hash'],first_logits=ev[0]['logits']['digest'],swaps=sum(z['after']['swaps']-z['before']['swaps']for z in ev),
                interruptions=len(rt),return_tokens=sum(z['prompt_tokens']for z in rt),recovered=sum(z['cached_tokens']for z in rt),
                timeouts=sum(v['stop']=='deadline'for v in turns),permissions=sum(v['stop']=='permission'for v in turns),uninvited=bool(scores['asked']and not scores['question_expected']))
            at+=len(calls);rows[tag]=scores
        assert at==len(q)==len(rec)
    if run_checks:save(check_file,proofs)
    return rows
def summarize(rows,reviewed=False):
    ok='accepted'if reviewed else'machine_pass'
    v=list(rows.values())
    m={k:sum(z[k]for z in v)for k in ['model_calls','output_tokens','input_tokens','cached','tool_count','wall','turns','prefill_s','decode_s','recovered','return_tokens','interruptions','swaps','question_expected','permissions','timeouts','scope','artifact','uninvited','handoff','content','verification','evidence','format_ok','machine_pass']}
    families=collections.defaultdict(list)
    for z in v:families[z['pair']].append(z)
    assert len(families)==24 and all(len(t)==2 for t in families.values())
    both=[k for k,t in families.items()if all(z[ok]for z in t)]
    neither=[k for k,t in families.items()if not any(z[ok]for z in t)]
    byarea={};byaction={}
    for key,out in [('area',byarea),('action',byaction)]:
        for group in sorted(set(z[key] for z in v)):
            g=[z for z in v if z[key]==group]
            out[group]=dict(n=len(g),complete=sum(z[ok]for z in g),seconds=sum(z['wall']for z in g))
    side=[x for x in v if x['action']in ('repair','act')]
    qcases=[x for x in v if x['question_expected']]
    other=[x for x in v if not x['question_expected']]
    m.update(n=len(v),success=sum(z[ok]for z in v),families=len(families),both=len(both),neither=len(neither),one=24-len(both)-len(neither),
        paired_pass=both,paired_fail=neither,area=byarea,decisions=byaction,rate=60*sum(z[ok]for z in v)/m['wall'],median_s=statistics.median(z['wall']for z in v),
        observed_questions=sum(z['asked']for z in v),needed_received=sum(z['asked']for z in qcases),choices_delivered=sum(z[ok]for z in qcases),
        intended_writes=len(side),file_correct=sum(z['artifact']and z['scope']for z in side),scoped_job_delivered=sum(z[ok]for z in side),
        unrequested_changes=sum(bool(z['changes'])for z in v if z['action']not in ('act','repair')),
        completed_at_first_pass=sum(z[ok]for z in other),first_visible_observed=sum(z['first_visible']is not None for z in v))
    return m
def reviewed(rows,labels):
    for key,v in rows.items():
        l=labels[key];assert l['sha']==digest(enc(v))
        assert type(l['accept'])is bool
        v.update(accepted=l['accept'],note=l['note'],reviewed_content=l['content'],reason=l['reason'])
    return dict(cases=rows,summary=summarize(rows,True))
def compare(a,b,success,paired):
    assert set(a)==set(b)
    n=len(a);wins=[k for k in a if not a[k][success]and b[k][success]]
    losses=[k for k in a if a[k][success]and not b[k][success]]
    totals=[sum(v['wall']for v in z.values())for z in [a,b]]
    grouped=collections.defaultdict(list)
    for k in a:grouped[a[k]['pair'if paired else 'family']].append(k)
    deltas=[sum(int(b[i][success])-int(a[i][success])for i in items)for items in grouped.values()]
    rng=random.Random(17481);boot=sorted(sum(rng.choices(deltas,k=len(deltas)))for _ in range(10000))
    result=dict(n=n,families=len(deltas),wins=wins,regressions=losses,net=len(wins)-len(losses),seconds=totals,change_pct=100*(totals[1]/totals[0]-1),
        family_bootstrap_net=[boot[249],boot[9749]],notes='Descriptive uncertainty by resampling observed families. Fixed anchors can be overfit. This is not a population or parity estimate.')
    if paired:
        result.update(new_scope_errors=[k for k in a if a[k]['scope']and not b[k]['scope']],new_uninvited=[k for k in a if not a[k]['uninvited']and b[k]['uninvited']],
            matching_first_inputs=sum(a[k]['first_prompt']==b[k]['first_prompt']for k in a),same_initial_cache=sum(a[k]['first_reuse']==b[k]['first_reuse']for k in a))
    return result
def reports(result):
    d=read(result/'capability.json')
    lab=read(result/'capability-review.json')if(result/'capability-review.json').exists()else None
    cap=capscore20.score(d,lab)
    save(result/'capability-grades.json',dict(cases=cap,summary=capscore20.summary(cap),format_controls=capscore20.format20.selfcheck(),notice='The locked mechanical grade is primary. Content review is separately attributed. The normalization replay was designed on v1 outputs and requires a new-family test.'))
    capsub=lambda m:{r['id']:r for r in cap.values()if r['mode']==m}
    save(result/'effort-delta.json',compare(capsub('direct'),capsub('high'),'delivery',False))
    save(result/'archive-grades.json',capscore20.archive(read(result/'archive.json')))
    rows=project(result,result)
    data=dict(cases=rows,summary=summarize(rows))
    save(result/'machine.json',data)
    if (result/'review.json').exists():
        final=reviewed(rows,read(result/'review.json'))
        save(result/'reviewed.json',final);print('Reviewed',final['summary']['success'])
    print('Machine',data['summary']['success'],'of',len(rows))
if __name__=='__main__':reports(RESULTS)
