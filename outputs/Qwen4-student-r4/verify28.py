"""Standard-library checks for a released R4 archive. Runs offline and cannot access the private study."""
from pathlib import Path
import json,hashlib,math,statistics,collections,re,runpy,sys
def check(root):
    if not __debug__:raise ValueError('Use normal Python settings, without -O.')
    root=Path(root).resolve(strict=True)
    read=lambda n:json.loads((root/n).read_bytes())
    sha=lambda n:hashlib.sha256((root/n).read_bytes()).hexdigest()
    sums=(root/'SHA256SUMS').read_text('utf8').splitlines()
    for line in sums:
        h,p=line.split('  ',1)
        assert (root/p).resolve().is_relative_to(root)and (root/p).is_file()and sha(p)==h,p
    base=read('upstream.json')
    assert len(base['tensors'])==100 and base['additional']==48
    assert base['bytes']==sum(2*math.prod(z['shape'])for z in base['tensors'].values())==7824575104
    build=read('r4-build.json')
    assert build['patch']==sha('r4.patch')
    diag=read('diagnostic.json')
    assert diag['numeric']['grad']<1e-8 and diag['numeric']['forward']<1e-8 and diag['numeric']['paged']==0
    assert len(diag['gradients'])==15 and min(diag['gradients'].values())>0
    assert all(x['native']==x['reconstructed'] and min(x['cosine'])>.965 for x in diag['observations'])
    calibrate=read('calibration.json')
    assert calibrate['on']['index']==calibrate['off']['index']and calibrate['on']['n']==4
    parser=read('parser.json');assert parser['engine']==build['digest']and parser['byte_splits']==1180
    assert len(parser['cases'])==10 and all(not z['new_draft']for z in parser['cases'])
    assert sum(z['old_draft_final']for z in parser['cases'])==2
    assert sum(z['new']>z['old']for z in parser['cases'])==3
    pa=read('patches.json');ref=read('patch-stats.json');assert len(pa['patches'])==24
    for k,x in ref['summary'].items():
        scores=[r['native']-r[k]for r in pa['patches']]
        assert x['switched']==sum((r['native']>0)!=(r[k]>0)for r in pa['patches'])
        assert math.isclose(x['shift'],statistics.mean(scores),abs_tol=1.e-7)
    m=read('probe-plan.json')['metadata'];nat=read('r3-native.json');f=read('path-control.json');ids=read('native-probes.json')['ids']
    assert len(nat['rows'])==len(m)==96 and len(set(t['topic']for t in m.values()))==12
    for a,b in zip(nat['base'],nat['rows'],strict=True):assert a['id']==b['id'] and a['tokens']==b['tokens']
    for k,rec in [('native_original',nat['base']),('native_r3',nat['rows']),('bf16_original',read('base-bf16.json')),('bf16_r3',pa['ordinary'])]:
        tops={z['id']:z['top'][0]for z in rec}if 'native'in k else{i:x['top']for i,x in rec.items()}
        assert sum(n==ids[str(m[i]['value'])][0]for i,n in tops.items())==f['hits'][k]
    assert read('teacher-plan.json')['bank']==sha('lesson-bank.json')
    assert read('teacher-plan.json')['code']==sha('source/audition28.py')
    teachers=read('teacher-results.json');tasks=read('lesson-bank.json')['jobs'];audit=read('teacher-audit.json')
    assert len(tasks)==80 and len(teachers['trials'])==4 and teachers['ceiling']<=5
    assert sum(t['requests']for t in teachers['trials'].values())==teachers['requests']
    for name,trial in teachers['trials'].items():
        assert set(q['id']for q in trial['rows'])==set(tasks)and len(trial['rows'])==80
        assert sum(v['success']for v in trial['rows'])==audit['policies'][name]['all']['correct']
        assert sum(v['clean']for v in trial['rows'])==audit['policies'][name]['all']['clean']
        u=trial['tokens'];a,b,c=read('teacher-plan.json')['prices'][trial['model']]
        assert math.isclose(trial['peak_estimate'],((u['prompt']-u['hit'])*a+u['hit']*b+u['output']*c)/1e6)
    assert math.isclose(sum(e['peak_estimate']for e in teachers['trials'].values()),teachers['peak_estimate'])
    curriculum=read('training.json');plan=read('design.json');opt=read('optimization.json')
    assert plan['course']==sha('training.json') and plan['subjects']==sha('test-inputs.json') and plan['contrast']==sha('training-contrasts.json')
    assert opt['plan']==sha('design.json')and opt['fit']==sha('source/train28.py')and opt['model']==plan['model']==sha('source/depth28.py')
    assert curriculum['teachers']==sha('teacher-results.json') and curriculum['script']==sha('source/mix28.py')
    assert len(curriculum['rows'])==128 and len(set(e['id']for e in curriculum['rows']))==128
    train=read('train-states.json');dev=read('dev-states.json')
    assert train['receipt']['n']==128 and dev['receipt']['n']==16
    assert sum(sum(a)for a in train['lengths'])==train['targets']
    assert all(len(x)==rec['segments'] for x,rec in zip(train['lengths'],curriculum['rows'],strict=True))
    assert len(read('training-contrasts.json')['contrasts'])==80
    weights=read('fit.json')['variants'];lock=read('transfer-lock.json')
    assert set(weights)=={'r4','upper'} and lock['fit']==sha('fit.json')and lock['test']==sha('scoring.json')
    assert read('scoring.json')['code']==sha('source/benchmark28.py')
    for tag,x in weights.items():
        assert len(x['logs'])==32 and [y['step']for y in x['states']]==opt['points']
        assert all(sum(z['tokens']for z in x['logs'][k:k+16])==train['targets']for k in (0,16))
        assert all(min(v)>0 for v in x['gradients'].values())
        assert x['choice']==min(x['states'],key=lambda y:(y['dev']['loss'],y['step']))
    ref=read('exports/same.json')
    for t,n in [('r4',15),('upper',9),('same',0)]:
        f='exports/'+t+'.json';w=read(f);assert lock['exports'][t]==sha(f)
        assert len(w['tensors'])==15 and sum(v['trained']for v in w['tensors'].values())==n
        if n:assert w['choice']==weights[t]['choice']
        for k,q in w['tensors'].items():
            assert q['base_error']<.013 and q['prior']==ref['tensors'][k]['prior']
            assert q['trained']==(q['prior']!=q['deployed'])==(q['changed_bytes']>0)
    p=read('parity.json')
    assert p['matched']and all(p['proof']['r3'][x]==p['proof']['same'][x]for x in ['cached','first','outcome','mask'])
    subjects=read('test-inputs.json')['subjects']
    assert not set(t['subject']for t in subjects.values())&set(t['item']['subject']for t in tasks.values())
    stats=runpy.run_path(str(root/'results28.py'))['aggregate'](root)
    assert stats==read('results.json') and stats['trials']==672 and stats['subjects']==64
    stream=runpy.run_path(str(root/'summarize_stream28.py'))['analyze'](root)
    assert stream==read('signals.json')and all(v['all']['n']==10 for v in stream['counts'].values())
    control=read('overlap-results.json')
    for tag in ['r3','r4']:
        rows=read('overlap/'+tag+'.json')['rows']
        assert len(rows)==80 and sum(v['success']for v in rows)==control['results'][tag]['correct']
    for tag in ['r3','r4','upper']:
        cases=read('ambiguity/'+tag+'.json')['rows']
        by={q['id']:q for q in cases}
        assert len(by)==32 and sum(by[f'p{i:02d}1']['exact']and by[f'p{i:02d}0']['exact']for i in range(16))==read('ambiguity-results.json')[tag]['both']
    app=read('app-results.json')
    for tag in ['r3','r4']:
        a=read('desktop/'+tag+'.json')
        assert a['config']['separate_channels']and a['config']['variant']==tag and len(a['rows'])==5
        assert [c['engine']for r in a['rows'].values()for e in r['events']for c in e['calls']]==a['usage']
        for k,v in a['rows'].items():
            e,=v['events'];assert app[k]['answer']==e['final']and e['stop']==app[k]['stop']and e['changed']==app[k]['effects']
            if app[k]['grade']:assert e['stop']=='end_turn'and app[k]['scope']
    assert runpy.run_path(str(root/'why28.py'))['summarize'](root)==read('failure-types.json')
    assert sha('source/edge28.py')==read('edge-plan.json')['source']
    assert read('edge-plan.json')['inputs']==read('edge-capture.json')['data']
    assert sha('source/menu28.py')==read('menu-plan.json')['script']
    assert runpy.run_path(str(root/'menu_results28.py'))['score'](root)==read('menu-results.json')
    assert runpy.run_path(str(root/'edge_results28.py'))['assess'](root)==read('edge-results.json')
    assert sha('source/stream28.py')==read('stream-plan.json')['script']
    assert sha('source/precision28.py')==read('ambiguity-plan.json')['source']
    assert sha('source/overlap28.py')==read('overlap-plan.json')['code']
    assert sha('source/app28.py')==read('app-plan.json')['source']
    assert sha('source/runtime28.py')==read('scoring.json')['runtime']
    assert sha('source/export28.py')==read('exports/r4.json')['driver']
    assert sha('parity.json')==lock['provenance']
    assert len({read('exports/'+t+'.json')['file']for t in ['same','upper','r4']})==3
    assert runpy.run_path(str(root/'repair28.py'))['design'](root)==read('revised-examples.json')
    assert sha('source/handoff28.py')==read('handoff-plan.json')['source']
    assert sha('signals.json')==read('handoff-plan.json')['prior']
    assert runpy.run_path(str(root/'handoff_results28.py'))['score'](root)==read('handoff-results.json')
    assert runpy.run_path(str(root/'application_results28.py'))['evidence'](root)==read('app-reads.json')
    assert sha('source/draft28.py')==read('draft-plan.json')['source']
    assert sha('source/draft_instance28.py')==read('draft-plan.json')['instance']
    assert runpy.run_path(str(root/'draft_results28.py'))['results'](root)==read('draft-results.json')
    continuation=read('edge-continuation.json')
    assert continuation['source']==sha('source/edge_continue28.py')and continuation['parent']==sha('source/edge28.py')
    assert continuation['proof']['r3']['rows']==16
    assert all(continuation['proof'][k]['rows']==160 for k in ('upper-rounded','r4-rounded'))
    assert sha('source/draft_match28.py')==read('draft-match.json')['source']
    assert sha('source/draft_probe28.py')==read('draft-probe.json')['source']
    assert sha('r4draft-build.json')==read('draft-probe.json')['build']
    assert sha('r4draft.patch')==read('r4draft-build.json')['patch']
    assert (root/'r4.patch').read_bytes().replace(b'self.layers.len()==41 && self.n_expert==256',b'matches!(self.layers.len(),40|41) && self.n_expert==256')==(root/'r4draft.patch').read_bytes()
    assert sha('source/draft_check28.py')==read('draft-check.json')['source']
    assert sha('draft-probe.json')==read('draft-check.json')['adapter']
    post=read('postflight.json')
    assert all(k in post['handoffs']for k in ['transfer','specificity','application','edge-native','edge-replay','edge-input','menu','stream','overlap'])
    seen=collections.Counter()
    for item in post['loaded']:
        seen[item['study']]+=1
        if item['role']in ['r4','upper','same']:assert item['live_path_checked']and item['payload']==read('exports/'+item['role']+'.json')['file']
        elif item['role']=='base':assert item['payload']is None
        else:assert item['role']=='r3' and item['payload']==read('edge/a040-r3.json')['weights']
    assert seen==dict(identity=2,transfer=9,stream=3,specificity=3,overlap=2,application=2,menu=3,handoff=3,draft=1,**{'draft-main':1,'draft-paired':2,'draft-verified':3}),seen
    assert post['profile_unchanged']and post['server_restored']and post['release_reserve_unchanged']and post['research_processes']==0
    assert read('trial.json')['binding']==read('exports/r4.json')['binding']
    assert read('ui.json')['sha256']==sha('explorer.html')
    return dict(study_files=len(sums),teacher_attempts=320,training=128,weight_count=weights['r4']['trainable'],paired_subjects=64,
        main_turns=672,menu_replays=648,high=30,desktop=10,immediate_correct={k:v['paired']['both_direct']for k,v in stats['totals'].items()})
if __name__=='__main__':print(check(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent))
