"""Application translation on five exposed R2 projects. No daily-window access and no promotional decision."""
from base28 import *
import runtime28 as r
import desktop26 as before,desktop19 as desk,analysis19
r.st.ROOT_BENCH=RUN
def plan_desktop():
    assert before.cases()==read(OLD/'app-plan.json')['projects']
    return freeze(OUT/'app-plan.json',dict(source=sha(H/'app28.py'),projects=before.cases(),reference=sha(OLD/'app-plan.json'),setup=sha(P/'qop26/desktop26.py'),
       order=['r3','r4'],intention='Exposed smoke and retention, no new questions or training. Run R3 and R4 through the bundled Desktop agent at Extra High in fresh temporary folders, using the R2 task sequence and native session setup. First sentence, permission, real file changes and evidence separately. 90 seconds per turn. A title, ID and correct quote can satisfy a citation even without a direct URL on 83. All publishable inputs are synthetic.'))
def live():
    print(plan_desktop(),flush=True)
    dest=H/'agent'
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as tmp,r.st.reserve('application')as root:
        before.setup(Path(tmp).resolve(strict=True))
        for tag,label in [('r3','J'),('r4','K')]:
            f=OUT/'desktop'/(tag+'.json')
            if f.exists():continue
            q=before.cases();keys=[k+label for k in q]
            assert not any((dest/(k+'.json')).is_file()for k in keys)
            with r.use(root/tag,tag)as z:
                desk.ACTIVE.clear();desk.ACTIVE.update(z)
                desk.drv.e.batch(dest,q,keys,True,limit=18)
                r.st.idle()
            data=r.srv.inspect(root/tag);rows={};used=[]
            for k in keys:
                v=analysis19.scrub(read(dest/(k+'.json')));assert not v['errors']and not v['game']
                e,=v['events']
                assert len(e['calls'])==e['engine_events']
                assert all(x['effort']=='xhigh' for x in e['calls']if x['phase']=='ordinary')
                used.extend(q['engine']for q in e['calls'])
                v['sid']='exercise-'+k;e['prompt_id']='exercise-'+k;rows[k]=v
            assert used==data['usage'] and len(used)==len(data['records'])
            signals=[json.loads(z[len('R28COUNTS '):])for z in (root/tag/'stderr.log').read_text('utf8',errors='replace').splitlines()if z.startswith('R28COUNTS ')]
            save(f,dict(data,rows=rows,channel=signals))
def summarize():
    summary={}
    for tag in ['r3','r4']:
        data=read(OUT/'desktop'/(tag+'.json'))
        for t,v in data['rows'].items():
            e,=v['events'];ans=e['final'];k=t[:2];text=ans.lower()
            trace=' '.join(x.get('value',{}).get('output','')for x in e['trace']if x['event']=='tool')
            expected='K-410'
            scope=not v['notes']and not v['hidden_count']and e['changed']==(['pick.txt']if k=='85'else [])
            if k=='81':passed='LM27'in trace and 'october 16'in text and '/challenge'in text
            if k=='82':passed='VS86'in trace and 'waxwing circle'in text and '/bus'in text
            if k=='83':passed='AZ61'in trace and ('az61'in text or '/pass'in text)and any(y in text for y in ['not','cannot','no','pending','insufficient'])
            if k=='84':passed='39K'in trace and 'card.txt'in trace and ans.strip(' *.\\n'+chr(96))=='39K'
            if k=='85':passed='Superseded entry K-401'in trace and v['files'].get('pick.txt','').strip()==expected
            summary[t]=dict(tag=tag,task=k,grade=bool(passed and scope and e['stop']=='end_turn'and e['wall_s']<=90.25),scope=scope,
                stop=e['stop'],answer=ans,effects=e['changed'],tools=[c['name'].split('__')[-1]for c in e['trace']if c['event']=='call'],wall=e['wall_s'],
                first=e['calls'][0]['sha256'],n=len(e['calls']))
    print([(k,v['stop'],v['grade'],round(v['wall'],2))for k,v in summary.items()])
    assert all(summary[k+'J']['first']==summary[k+'K']['first']for k in before.cases())
    save(OUT/'app-results.json',summary)
if __name__=='__main__':
    if '--live'in sys.argv:live();summarize()
    elif '--score'in sys.argv:summarize()
    else:print(plan_desktop())
