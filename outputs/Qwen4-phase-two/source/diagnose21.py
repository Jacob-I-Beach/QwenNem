"""What changed when the controller spent extra effort? Development analysis, no training."""
from paths21 import *
import collections
def run():
    data=read(OUT/'results.json');r=data['rows'];m=data['matches']
    v={t:q for i in range(6)for t,q in read(OUT/('block-'+str(i)+'.json'))['data'].items()}
    switched=[]
    for k,p in m.items():
        if not p['escalated']:continue
        b,c=(r[k+j]for j in 'BC')
        e,f=(v[k+j]['events'][0]for j in 'BC')
        ix=c['switch_view']
        g=f['views'][ix]['routing']
        bv=e['views'][ix]['routing'] if len(e['views'])>ix else None
        u=e['calls'][bv['start_call']] if bv else None
        z=f['calls'][c['switch_at']]
        bp=u['engine'] if u else None
        same_input=bool(bv and bv['initial_input']==g['initial_input'])
        aligned=p['switch_evidence_equal'] and p['actions_before_switch_equal']
        prior=c['actions_so_far']
        moment='after a write'if c['switched_after_edit']else'after a draft'if c['retry']else'after an observation'
        # The nearby B input is the counterpart to a C retry only as a costed first attempt.
        step_delta=(c['switch_seconds']-bp['prefill_ms']/1000)if bp and not c['retry']else None
        btime=round(b['wall']-bv['at'],4)if bv else None
        ctime=round(c['wall']-g['at'],4)
        switched.append(dict(id=k,project=c['title'],reason=c['trigger'],stage=moment,
            calls_before=prior,n_observations=g['visible_observations'],observation_sha256=g['evidence_hash'],
            matched_visible_history=aligned,identical_unmodified_body=same_input,
            b_delivery=b['accepted'],c_delivery=c['accepted'],gain=c['accepted']-b['accepted'],
            c_added_seconds=round(c['wall']-b['wall'],4),
            b_after_point_s=btime,c_after_point_s=ctime,post_difference_s=round(ctime-btime,4)if btime is not None else None,
            b_call_s=None if not bp else bp['prefill_ms']/1000,c_switch_read_s=c['switch_seconds'],extra_switch_read_s=step_delta,
            b_cached=None if not bp else bp['cached_tokens'],c_cached=c['switch_cached'],
            b_input=None if not bp else bp['prompt_tokens'],c_input=c['switch_input'],
            b_review=b['note'],c_review=c['note'],triggered_retry=c['retry']))
    factual={k:[j for j in 'ABC' if r[k+j]['claim_error']]for k in m}
    interventions={k:[j for j in 'ABC' if r[k+j]['user_question'] or r[k+j]['permission']] for k in m}
    side={k:[j for j in 'ABC' if not r[k+j]['scope']]for k in m}
    raw={k:[j for j in 'ABC' if r[k+j]['raw']]for k in m}
    matched=[u for u in switched if u['matched_visible_history'] and u['extra_switch_read_s'] is not None]
    allrows=list(r.values())
    def tally(arm):
        rows=[x for x in allrows if x['arm']==arm];steps=[x['first'] for x in rows if x['first']is not None]
        return dict(first_text_n=len(steps),first_text_median=statistics.median(steps),no_usable_final=[x['case']for x in rows if x['deadline']],
            single_reply=sum(x['n']==1 for x in rows),model_calls=sum(x['n']for x in rows),tool_calls=sum(x['tool_n']for x in rows),
            ask_count=sum(x['user_question']for x in rows),avoidable_asks=sum(x['avoidable_question']for x in rows),
            partial_answer_before_deadline=sum(x['deadline']and x['first']is not None for x in rows),cold_first=[x['case']for x in rows if not x['first_cached']],
            scope_misses=[x['case']for x in rows if not x['scope']],format_only=[x['case']for x in rows if x['relaxed']and not x['accepted']],
            unsupported=[x['case']for x in rows if x['claim_error']],form_relaxed=sum(x['relaxed']for x in rows),core_content=sum(x['review_content']for x in rows),
            observed_main_topics={'read_only':sum(x['accepted']and not x['action_expected']and not x['required_question']for x in rows),'requested_edit':sum(x['accepted']and x['action_expected']for x in rows),'private_decision':sum(x['accepted']and x['required_question']for x in rows)})
    stats=dict(active=len(switched),matched_nonretry=len(matched),after_write=[x['id']for x in switched if x['stage']=='after a write'],
        switched_gains=[x['id']for x in switched if x['gain']==1],switched_losses=[x['id']for x in switched if x['gain']==-1],
        read_difference_s=sum(u['extra_switch_read_s']for u in matched),
        post_switch_added_s=sum(u['post_difference_s']for u in matched),full_switched_added_s=sum(x['c_added_seconds']for x in switched),
        ordinary_matched_read_s=sum(x['b_call_s']for x in matched),new_read_s=sum(x['c_switch_read_s']for x in matched),
        unchanged_no_trigger=[k for k,x in m.items() if not x['escalated'] and x['same_files_bc']and x['same_text_bc']and x['same_stop_bc']and x['same_action_names_bc']and x['same_observed_result']])
    receipt=dict(switches=switched,switch_summary=stats,per_arm={j:tally(j)for j in 'ABC'},raw_pass=raw,
        intervention={k:v for k,v in interventions.items()if v},unsupported={k:v for k,v in factual.items()if v},scope={k:v for k,v in side.items()if v},
        caveat='A matched observation digest and prior tool arguments do not prove identical model state. Call IDs, caching, and generated text can differ. Switch cost is prefill on the first changed invocation. Time after the decision includes all downstream costs or timeout. A switch can coincide with correct work without causing it.')
    checks={}
    for n in range(6):
        row={}
        for arm in 'ABC':
            other=[v for v in r.values()if v['arm']==arm and v['worker']!=n]
            assert len(other)==20
            row[arm]=dict(seconds=sum(v['wall']for v in other),delivered=sum(v['accepted']for v in other))
        checks[str(n)]=row
    receipt['omit_one_worker']=checks
    save(OUT/'decision-audit.json',receipt)
    print('Trigger screen',stats)
    return receipt
if __name__=='__main__':run()
