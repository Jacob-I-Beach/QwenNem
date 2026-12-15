from metrics import *
import csv
def summarize():
    views=[read(OUT/f'measurements-mtp{k}.json') for k in (0,1)]
    assert all(v['valid']for v in views)
    facts=[];rows=[]
    for m,d in enumerate(views):
        records=read(OUT/f'requests-mtp{m}.json')
        for case in ORDER:
            result=d['case_results'][case]
            assert result['unchanged'] and result['map_hashes']==1 and result['visible_hashes']==1
            v=result['top16']
            facts.append(dict(drafting=m,case=case,finish=result['original_finish'],verified_layers=result['committed_rows'],
                within_five_percent=v['P9_within_5pct_of_P8_fraction'],within_one_percent=v['P9_within_1pct_of_P8_fraction'],
                mass_8=v['P8']['mean'],ratio12=v['weights']['12']['ratio_to_native']['mean'],ratio16=v['weights']['16']['ratio_to_native']['mean'],
                extra_static_placement=v['placement']['9-16']['static_resident_fraction']))
        for r in d['layer_test']['layers']:rows.append(dict(drafting=m,**r))
    for name,selected in [('per-task.csv',facts),('per-layer.csv',rows)]:
        with (OUT/name).open('w',encoding='utf8',newline='') as file:
            w=csv.DictWriter(file,fieldnames=list(selected[0]));w.writeheader();w.writerows(selected)
    control0=read(OUT/'requests-mtp0.json');control1=read(OUT/'requests-mtp1.json')
    def release(a):return {x['key']:x for x in a if x['mode']=='release' and x['rep']==1}
    a=release(control0);b=release(control1)
    d=[k for k in ORDER if a[k]['answer_sha256']!=b[k]['answer_sha256']]
    before=read(HERE/'runs/primary/rows-1.json')
    assert len(before)==20 and all(t['mode']=='release'for t in before)
    initial=release(before)
    e=[k for k in ORDER if initial[k]['answer_sha256']!=b[k]['answer_sha256']]
    verified=[]
    for m,folder in [(0,'primary'),(1,'draft-restart')]:
        trace=HERE/'runs'/folder
        rows=read(OUT/f'requests-mtp{m}.json')
        for x in rows:
            assert read(trace/(x['variant']+'-'+str(m))/(x['mode']+'-'+x['key']+'-'+str(x['rep'])+'.json'))==x
        verified.extend(rows)
    result=dict(matched_requests=len(verified),total_tokens=sum(r['generated']for r in verified),
      total_layers_selected_rows=sum(x['integrity']['eligible_rows_checked_with_repeats']for x in views),
      committed_layer_scores_with_repeats=sum(x['integrity']['committed_rows_checked_with_repeats']for x in views),
      unique_per_mode_before_repeat=sum(x['observed']['rows']for x in views),prompt_variants=len(ORDER),
      max_abs_error=max(x['integrity']['max_abs_scale_error'] for x in views),
      top8_set_errors=sum(x['integrity']['selection_set_errors']for x in views),
      top8_order_disagreements=sum(x['integrity']['order_disagreements']for x in views),
      truncated_unique=[k for k in ORDER if a[k]['finish']=='length' or b[k]['finish']=='length'],
      cross_condition_visibly_different=d,excluded_incomplete_requests=len(before),excluded_same_draft_other_slot_different=e,
      startup_slots={'no_draft':a['table']['slots'],'one_draft':b['table']['slots'],'excluded':initial['table']['slots']},
      fresh_restoration=read(HERE/'runs/draft-restart/restored.json'),initial_restoration=read(HERE/'runs/primary/restored.json'),
      note='One matched run per condition and its reverse-order repetition. Scores from eligible committed target steps only. Initial next-token prediction before decode omitted. The two configurations and reruns do not enlarge the number of prompts. No claim that drafting was the sole cause of cross-configuration differences.')
    save(OUT/'verification.json',result)
    print(result)
    for x in views:
        y=x['observed']
        print('Draft',x['draft'],y['positions'],y['P9_within_5pct_of_P8_fraction'],y['P9_within_1pct_of_P8_fraction'],y['weights']['12']['ratio_to_native']['median'],y['weights']['16']['ratio_to_native']['median'],y['placement']['9-16'])
if __name__=='__main__':summarize()
