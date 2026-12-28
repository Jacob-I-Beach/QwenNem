"""Secondary D3 checks. Keep request, action, answer and timing apart."""
from collections import Counter,defaultdict
import statistics
def label(r):
    if r['needed']:
        if not r['actions']:return 'no_call'
        if r['route']:return 'exact'
        return 'extra_with_hit' if r['request_right'] else 'never_found'
    return 'unnecessary' if r['actions'] else 'no_lookup'
def outcome(r):
    if r['passed']:return 'delivered'
    if not r['stop'] or not r['answer']:return 'unfinished'
    if not r['core']:return 'incorrect'
    if not r['supported']:return 'unsupported'
    if not r['contract']:return 'format'
    if not r['route']:return 'unnecessary_or_incorrect_call'
    if not r['on_time']:return 'late'
    raise ValueError(r['key'])
def clock(rows):
    return dict(n=len(rows),delivery=sum(x['passed']for x in rows),core=sum(x['core']for x in rows),
        ms=sum(x['ms']for x in rows),median_ms=statistics.median(x['ms']for x in rows),
        prompt=sum(u['prompt_tokens']for x in rows for u in x['usage']),
        reuse=sum(u['cached_tokens']for x in rows for u in x['usage']),
        output=sum(u['completion_tokens']for x in rows for u in x['usage']),
        read_ms=round(sum(u['prefill_ms']for x in rows for u in x['usage']),2),
        decode_ms=round(sum(u['decode_ms']for x in rows for u in x['usage']),2),
        word_median=statistics.median(len(x['answer'].split())for x in rows))
def inspect(data):
    summary={}
    for arm in ('base','frozen','single','varied'):
        group=[r for r in data if r['arm']==arm]
        info={}
        if arm!='single':
            main=group[:32]
            info['primary']=dict(time=clock(main),partition=dict(Counter(map(outcome,main))),
                without_slowest=clock([x for x in main if x is not max(main,key=lambda a:a['ms'])]),
                exact_output_only=sum(x['stop'] and x['on_time'] and x['contract'] for x in main),
                sql_diagnostic=sum(x['domain']=='SQL' and x['core'] and not x['passed']for x in main))
        tool=[r for r in group if r['domain']=='Tools']
        for effort in ('high','none'):
            part=[r for r in tool if r['effort']==effort]
            needed=[r for r in part if r['needed']]
            avoid=[r for r in part if not r['needed']]
            missing=[r for r in avoid if r['id']in ('caption1','orchard1')]
            revised=[r for r in avoid if r['id']in ('kiln1','freight1','valve1','seating1')]
            assert len(missing)==4 and len(revised)==8
            slices={k:[v for v in part if v['order']==k]for k in ['0123','2301']}
            pairs={k:{v['id']:v for v in vs}for k,vs in slices.items()}
            p,q=pairs.values()
            def changed(y):
                return sorted(k for k in p if p[k][y]!=q[k][y])
            info[effort]=dict(dispositions=dict(Counter(map(label,part))),need_pass=sum(r['passed']for r in needed),
                avoid_pass=sum(r['passed']for r in avoid),clarify_core=sum(r['core']for r in missing),
                revise_core=sum(r['core']for r in revised),extra_despite_supplied=sum(r['read']for r in revised),
                correct_answer_after_extra=sum(r['core']and r['read']for r in avoid),
                changed_active=changed('read'),changed_route=changed('route'),changed_core=changed('core'),changed_delivery=changed('passed'),
                stable_right=sum(p[k]['route'] and q[k]['route']for k in p),
                both_deliver=sum(p[k]['passed'] and q[k]['passed']for k in p),
                change_order_latency_ms=sum(q[k]['ms']-p[k]['ms']for k in p),
                paired_without_restart_case_ms=sum(q[k]['ms']-p[k]['ms']for k in p if k!='kiln1'),
                both_without_restart=sum(p[k]['passed'] and q[k]['passed']for k in p if k!='kiln1'),
                tokens={k:clock(v)for k,v in slices.items()})
        summary[arm]=info
    tasks={a:[q for q in data if q['arm']==a and q['domain']=='Tools']for a in summary}
    for a,group in tasks.items():
        assert len(tasks['base'])==len(group)==48
        assert all(x['index']==y['index']and x['wires'][0]==y['wires'][0]for x,y in zip(tasks['base'],group))
        summary[a]['different_from_base']={key:[x['index']for x,y in zip(tasks['base'],group)if x[key]!=y[key]]for key in ('route','actions','answer','core','passed')}
    return summary
