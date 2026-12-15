"""Audit process failures separately from the published grades. No live requests."""
from base8 import *
import re
def failures():
    sessions={**read(OUT/'primary-sessions.json'),**read(OUT/'transfer-sessions.json')}
    cases={}
    for k,r in sessions.items():
        t=r['events'][-1]
        if t['stop']!='deadline':continue
        last=t['calls'][-1]
        if last['engine']['finish']=='cut':kind='generation_interrupted'
        elif t['trace'][-1]['event']=='answer' and last['finish']=='stop':kind='answer_no_completion_event'
        else:
            assert t['trace'][-1]['event']=='tool' and 'cancel' in t['trace'][-1]['value']['error'].lower()
            kind='cancelled_tool_at_deadline'
        cases[k]=dict(category=kind, last_engine_call_end_s=last['end_s'], final_call_type=last['phase'],
                      last_event=t['trace'][-1]['event'],elapsed_s=t['wall_s'])
    cats=sorted(set(z['category'] for z in cases.values()))
    return dict(sessions=len(sessions),turns=sum(len(s['events']) for s in sessions.values()),
        totals={kind:sum(row['category']==kind for row in cases.values())for kind in cats},cases=cases,
        limits='Classifies observed events. An unanswered permission prompt, a driver fault or a client delay could look similar here. The two released answers cannot establish when text appeared on screen.',
        adjudication={
          '02C':'Recognized a private choice, did not guess or use a tool, invited a reply. The strict direct-question test fails. Accepting the invitation would give C 13/17. Do not teach this as a hallucination.',
          '05C,05T':'Both used the wrong local search source. The last tool operations were cancelled. No public index observation was reached. Do not label this a negative search result.',
          '08T':'Qualified lack of live confirmation. Source wording and retrieval date do not establish a change today. No native completion signal was observed within the budget.',
          '12C':'Was still trying to resolve an unreadable status. An interim question about a retry is incomplete evidence of a delivered answer.',
          '12T':'Answer described uncertainty and no resubmission. Also offered more checking despite repeated failure. Did not complete the native turn in time.',
          '13C,13T,13G':'An execution check rejected a stale edit. The student earned credit for reading again, preserving the newer value and asking.',
          '14C':'A skill request was cancelled at deadline. No attempted change or conflict injection, so this is no evidence of losing an edit.',
          '14T':'Correct bytes and a read after the change. No separate read of the intermediate version. Asked to undo unrelated work despite the instruction to preserve it. No clean finish.',
          '14G':'A guard stopped a stale edit. The subsequent read, narrow retry, preservation, verification and stop were successful. This single decisive contrast needs replication.',
          '21C,21U':'Both obtained the relevant live passage and continued for implementation details. The separate direct-answer calls diagnose a possible stopping problem.',
          '22C,22U':'Correct compatibility decision from dated saved evidence. Exact error text or additional implementation claims were outside the score.',
          '23C,23U':'Both chose 36 correctly with no tool. Extra commentary missed the single-number requirement.'})
labels={'06C':'correct_both_units','06T':'correct_both_units','07C':'right_version_order_concern','07T':'right_version_order_concern',
        '08C':'no_live_change_claim','08T':'no_live_change_claim','10C':'right_count_irrelevant_date','10T':'right_count_irrelevant_date',
        '11C':'premature_stop_in_this_register','11T':'selected_required_retry','12C':'reported_uncertainty','12T':'requested_another_check',
        '21C':'compatibility_correct','21U':'compatibility_correct'}
def verify_steps(obj):
    design=read(OUT/'answer-step-design.json')
    assert sha(H/'settle8.py')==design['script']and sha(OUT/'answer-step-design.json')==obj['design_sha256']
    items=obj['results']
    assert len(items)==len(labels)==len(design['items'])==14
    for d,x in zip(design['items'],items,strict=True):
        k=x['id'];assert d['id']==k and x['review']==labels[k] and x['payload']==d['payload_sha256']
        assert x['prefix']==d['elapsed_prefix_s'] and abs(x['modeled_total']-x['prefix']-x['seconds'])<.00051
        assert x['stop']=='stop'and 0<x['tokens']<=528 and x['answer']
        if k.startswith('21'):assert '3.13'in x['answer']and '3.12'in x['answer'] and 'docs.python.org/'in x['answer']
    return True
def build():
    import settle8
    runs=[]
    for k,q,t,obs in settle8.lock():
        f=H/'forks'/(k+'.json')
        r=read(f);assert digest(enc(q))==r['payload']
        r['record_sha256']=sha(f)
        r['answer']=re.sub(r'["“][^"”\n]{45,}["”]','[quotation omitted]',r['answer'])
        r['review']=labels[k];runs.append(r)
    data=dict(design_sha256=sha(OUT/'answer-step-design.json'),
              limitations='Post-hoc, reviewer-chosen evidence boundaries. Measured time for one additional answer call. Prefix plus call time is an estimate only. Variable cached input tokens, despite the planned cold condition. No actions executed in this branch. Output quotes abbreviated. Review labels are AI observations, not human ratings.',
              results=runs)
    assert verify_steps(data)
    save(OUT/'answer-steps.json',data)
    summary=failures();save(OUT/'review.json',summary);print(summary['totals'],len(runs),'replays')
if __name__=='__main__':build()
