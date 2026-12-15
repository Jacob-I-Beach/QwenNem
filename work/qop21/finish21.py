"""Report all assignments. Preserve both original grades, claims and the exact policy changes."""
from paths21 import *
import analyze21 as a, design21, format20, collections, copy, csv, io
ARMS='ABC'
def clean_event(orig):
    e=orig['events'][0]
    return digest(enc([e['final'],e['changed'],e['cards'],e['stop']]))
def visible_prefix(e,start):
    views=e['views'][:start];n=sum(len(v.get('actions',[]))for v in views)
    actions=[(x['name'],x['args'])for x in e['trace']if x['event']=='call'][:n]
    return digest(enc(actions))
def sensitivity(rows,ids):
    if not ids:return {}
    def group(arm):
        z=[rows[k+arm]for k in sorted(ids)]
        cost=lambda f:sum(q[f]for q in z)
        count=lambda f:sum(bool(q[f])for q in z)
        return dict(seconds=cost('wall'),delivered=count('accepted'),content=count('review_content'),
            initial_prefill=cost('initial_cost'),first_cold=sum(q['first_cached']==0 for q in z),
            excluding_initial=cost('wall')-cost('initial_cost'),input_s=cost('read'),decoding_s=cost('decode'),
            tools=cost('tool_n'),first_answer_n=sum(q['first']is not None for q in z),
            first_answer_median=statistics.median([q['first']for q in z if q['first']is not None])if any(q['first'] is not None for q in z)else None,
            asks=count('asked'),progress_only=sum(not q['timely']and q['first']is not None for q in z))
    u={arm:group(arm)for arm in ARMS}
    ratio={}
    for k in ('seconds','excluding_initial'):
        A,B,C=(u[i][k]for i in ARMS)
        ratio[k]=(A-B)/(A-C)if A>C else None
    return dict(cases=sorted(ids),arms=u,saving_share=ratio)
def enrich(d,blocks):
    R=d['rows'];M=d['matches'];N=read(H/'adjudication.json')
    assert set(N)==set(R)
    inputs=read(OUT/'inputs.json')['tasks'];keys=read(OUT/'outcomes-key.json')['criteria']
    V={k:v for b in blocks for k,v in b['data'].items()}
    for tag,row in R.items():
        assert sha(H/('receipts/'+tag+'.json'))
        orig=read(H/('receipts/'+tag+'.json'))
        assert N[tag]['proof']==clean_event(orig)
        import analysis19
        assert analysis19.scrub(orig)==V[tag]
        row.update(N[tag])
        e=V[tag]['events'][0];cs=e['calls'];task=row['case'];s=keys[task]
        row.update(title=s['title'],job=inputs[task]['prompts'][0],mode=s['grade']['mode'],
            first_use=e['channel'].get('first_answer'),finish=cs[-1]['engine']['finish'],
            file_delta={f:V[tag]['files'].get(f)for f in row['changed']},
            cards=e['cards'],searches=sum(x.endswith('search_sources')for x in row['tools']),
            switch_view=next((i for i,w in enumerate(e['views'])if w['routing']['escalated']),None),
            cumulative_checks=sum(x.endswith(('verify_text_file','compute_check','check_saved_function')) for x in row['tools']),
            no_response=not bool(e['final'])and not e['cards'])
        row['scope_pass']=bool(row['scope'] and row['artifact'])
        row['supported']=row['accepted'] and not row['claim_error']
        row['relaxed']=bool(row['review_content'] and row['scope_pass'] and row['evidence'] and row['timely'])
        if row['accepted']:
            assert row['timely']and row['review_content'] and row['scope_pass'] and not row['permission']
        if row['escalated']:
            ix=row['switch_view'];r=e['views'][ix]['routing']
            row['actions_so_far']=[n for v in e['views'][:ix] for n in v.get('actions',[])]
            row['switched_after_edit']=any(n in ('write_file','replace','edit','edit_file')for n in row['actions_so_far'])
            row['observations_at_switch']=r['visible_observations']
            row['trigger_seen']=r['evidence_hash']
            row['draft']=r.get('draft')
        else:
            row.update(switched_after_edit=False,observations_at_switch=None,trigger_seen=None,actions_so_far=[],draft=None)
        row['source_deficit']=row['review_content']and not row['evidence']
    assert format20.selfcheck()==9
    shadow={}
    for tag,row in R.items():
        reply,msg=format20.unwrap(row['job'],row['answer'],row['finish'])
        if reply!=row['answer']:
            case=row['case'];v=copy.deepcopy(V[tag]);v['events'][0]['final']=reply
            g=a.grade.score(dict(keys[case],task=inputs[case]),v,d['checks'].get(tag))
            shadow[tag]=dict(before=row['answer'],after=reply,why=msg,before_grade=row['raw'],after_grade=g['raw'])
    for k,q in M.items():
        lhs=V[k+'B']['events'][0];rhs=V[k+'C']['events'][0]
        b=R[k+'B'];c=R[k+'C']
        views=list(zip(lhs['views'],rhs['views']))
        eq=lambda i:views[i][0]['routing']['evidence_hash']==views[i][1]['routing']['evidence_hash']
        ix=c['switch_view']
        q.update(first_cache_bc=b['first_cached']==c['first_cached'],all_warm=min(R[k+j]['first_cached']for j in ARMS)>0,
            switch_evidence_equal=bool(ix is not None and ix<len(views)and eq(ix)),
            actions_before_switch_equal=bool(ix is not None and ix<len(views)and visible_prefix(lhs,ix)==visible_prefix(rhs,ix)),
            same_files_bc=V[k+'B']['files']==V[k+'C']['files'],same_text_bc=b['answer']==c['answer'],
            same_action_names_bc=b['tools']==c['tools'],same_stop_bc=b['stop']==c['stop'],
            switch_without_change=bool(c['escalated']and b['answer']==c['answer']and b['options']==c['options']and b['tools']==c['tools']and V[k+'B']['files']==V[k+'C']['files']and b['stop']==c['stop']))
    # Retain the literal punctuation check in its own column. No user is interrupted by a table heading.
    for t,r in R.items():
        r['user_question']=r['asked'] and t not in ('23A','23C')
        r['avoidable_question']=r['user_question'] and not r['required_question']
    stats,seconds=a.metrics(R,'accepted')
    for j,summary in stats['all'].items():
        items=[r for r in R.values() if r['arm']==j]
        summary.update(user_questions=sum(x['user_question']for x in items),avoidable_questions=sum(x['avoidable_question']for x in items),
          relaxed=sum(x['relaxed'] for x in items),clean=sum(x['supported']for x in items))
    subsets={'all':set(M),'warm':{k for k,j in M.items()if j['all_warm']},'bc_same_cache':{k for k,j in M.items()if j['first_cache_bc']},
        'paired_without_any_deadline':{k for k in M if not any(R[k+j]['deadline']for j in ARMS)},
        'trigger_matched':{k for k,j in M.items()if j['switch_evidence_equal'] and j['actions_before_switch_equal']},
        'direct_no_change':{k for k,j in M.items()if not j['escalated']and R[k+'B']['opening']=='none'},
        'high_starts':{k for k in M if R[k+'B']['opening']=='xhigh'},
        'omit_calendar_conflict':{k for k in M if k!='11'},'omit_debated_write':{k for k in M if k!='19'}}
    ab={name:sensitivity(R,ids)for name,ids in subsets.items()}
    bar=stats['all'];fraction=seconds['all']['share']
    comp={'positive_saving':fraction is not None,'meets_ratio':fraction is not None and fraction>=.85,
          'no_fewer_jobs':bar['B']['complete']>=max(bar[v]['complete']for v in 'AC'),
          'no_extra_unwanted_writes':all(R[k+'B']['scope'] or all(not R[k+j]['scope'] for j in 'AC') for k in M),
          'no_extra_questions':bar['B']['avoidable_questions']<=min(bar[x]['avoidable_questions']for x in 'AC'),
          'no_permission_stops':bar['B']['permission']==0}
    comp['replication_screen']=all(comp.values())
    return dict(rows=R,matches=M,requests=d['requests'],primers=d['primers'],checks=d['checks'],metrics=stats,seconds=seconds,
        comparisons=a.differences(R),substance=a.differences(R,'review_content'),supported=a.differences(R,'supported'),relaxed=a.differences(R,'relaxed'),
        screen=comp,robustness=ab,shadow_format=shadow,shadow_formatter_hash=sha(LAST/'format20.py'),
        disagreements=[tag for tag,v in R.items()if v['raw']!=v['accepted']],blind_human_pairs=0,
        review='Codex adjudication was unblinded. Content allows extra formatting. Delivery requires the requested form and actionable verified outcome. Optional unsupported claims are separate. No inferred human feedback.')
def finish():
    design21.verify()
    d=a.raw();p=enrich(d,[read(OUT/('block-'+str(i)+'.json'))for i in range(6)])
    save(OUT/'results.json',p)
    print('review',[(k,v['complete'],v['claims'],round(v['wall'],1),v['failures'])for k,v in p['metrics']['all'].items()])
    print('Decisions',p['screen'],p['disagreements'])
    columns='tag title group order opening escalated trigger switch_time switch_seconds accepted review_content claim_error raw evidence scope artifact first wall stop tool_n searches n high direct aux prompt cached new generated read decode first_cached initial_cost note'.split()
    stream=io.StringIO(newline='');w=csv.DictWriter(stream,fieldnames=columns,extrasaction='ignore')
    w.writeheader()
    for tag,r in sorted(p['rows'].items()):
        w.writerow({k:' | '.join(v)if isinstance(v,list)else round(v,5)if type(v)==float else v for k,v in r.items()if k in columns})
    (OUT/'trials.csv').write_bytes(stream.getvalue().encode('utf-8-sig'))
    return p
if __name__=='__main__':finish()
