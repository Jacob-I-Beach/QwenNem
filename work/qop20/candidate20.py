"""Repeat the frozen program under a separately named configuration. Read-only by default."""
from paths20 import *
import run20,desktop20,score20,capscore20,argparse
def check_tag(v):
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,35}',v)or v in ('baseline','original','active','latest','nul','con','prn','aux')or re.fullmatch(r'(com|lpt)[1-9]',v):raise ValueError('Choose an unused short research run ID.')
    return v
def pair_tables(reference,trial):
    d={}
    for mode in ['direct','high']:
        def select(p):return {x['id']:x for x in read(p/'capability-grades.json')['cases'].values()if x['mode']==mode}
        l,r=select(reference),select(trial)
        assert all(l[i]['input_hash']==r[i]['input_hash']for i in l)
        d[mode]=score20.compare(l,r,'delivery',False)
    l,r=[read(p/'machine.json')['cases']for p in [reference,trial]]
    d['projects']=score20.compare(l,r,'machine_pass',True)
    d['long']={s:{k:read(p/'archive-grades.json')[k]for k in ['delivery','actual','cold','warm']}for s,p in [('baseline',reference),('other',trial)]}
    def worth(q):
        return q['net']*32>=3*q['n'] and q['change_pct']<=5 or q['net']>=0 and q['change_pct']<=-15
    d['screen']=dict(any_improvement=any(worth(d[k])for k in ('direct','high','projects')),
        nonnegative_all=all(d[k]['net']>=0 for k in ('direct','high','projects')),
        scope_ok=not d['projects']['new_scope_errors'],operator_ok=not d['projects']['new_uninvited'],
        semantic_and_claim_review_required=True,matched_adaptive_replication_required=True,can_promote=False)
    d['screen']['requires_investigation']=any(d[k]['regressions'] for k in ('direct','high','projects'))or not d['long']['other']['delivery']
    return d
def verify_noop(p):
    control=read(p/'release-check.json')
    if not control['equal']:raise ValueError('Stock parity failed.')
    base=read(p/'capability.json');expected=read(RESULTS/'capability.json')
    if base['config']['policy']!=expected['config']['policy']:raise ValueError('No-op comparison requires matched fixed placement.')
    return all(v['text']==u['text']and v['stop']==u['stop'] and a['logits']==b['logits'] for v,u,a,b in zip(base['replies'],expected['replies'],base['records'],expected['records'],strict=True))
def execute(tag,placement,treatment,live):
    check_tag(tag)
    variant=PRIOR/'variants'/treatment/'binding.json'if treatment!='base'else None
    if variant:
        assert treatment in ('noop','truth','opening','both','random')
        assert sha(variant)==read(PRIOR/'fits.json')['fits'][treatment]['export']['manifest']
    run20.require()
    summary=dict(protocol=sha(SUITE/'protocol.json'),run=tag,placement=placement,treatment=treatment,overlay=sha(variant)if variant else None)
    dest=OUT/'experiments'/tag
    if treatment not in ('base','noop')and live:
        assert placement=='numbers','Use fixed placement for weight attribution first.'
        assert any(read(p).get('noop_verified')and read(p).get('protocol')==summary['protocol']for p in (OUT/'experiments').glob('*/complete.json')),'No current same-protocol unchanged overlay control.'
    if not live:return summary
    if treatment=='noop'and placement!='numbers':raise ValueError('The unchanged-overlay control uses the fixed numerical set.')
    root=H/'repeats'/tag
    assert not root.exists()and not dest.exists()
    assert dest.resolve().is_relative_to(OUT.resolve()) and root.resolve().is_relative_to(H.resolve())
    root.mkdir(exist_ok=False,parents=True);dest.mkdir(exist_ok=False,parents=True)
    save(dest/'run.json',summary)
    active=run20.st;active.ROOT_BENCH=root
    with active.reserve('repeat')as region:
        before=run20.RESULTS
        try:
            run20.RESULTS=dest
            run20.smoke(region)
        finally:run20.RESULTS=before
        run20.direct(region,dest,placement,variant)
        if treatment=='noop':assert verify_noop(dest),'No-op response mismatch'
        run20.archive(region,dest,placement,variant)
        desktop20.live(region,dest,placement,variant)
    score20.reports(dest)
    save(dest/'vs-baseline.json',pair_tables(RESULTS,dest))
    save(dest/'complete.json',dict(summary,finished=now(),noop_verified=treatment=='noop'and verify_noop(dest)))
    return summary
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('tag')
    parser.add_argument('--placement',choices=['numbers','adaptive','warm','blankreset','reset','story'],default='numbers')
    parser.add_argument('--treatment',choices=['base','noop','truth','opening','both','random'],default='base')
    parser.add_argument('--live',action='store_true',help='Run the isolated study on the actual desktop. Default only prints the plan.')
    args=parser.parse_args()
    print(execute(args.tag,args.placement,args.treatment,args.live))
