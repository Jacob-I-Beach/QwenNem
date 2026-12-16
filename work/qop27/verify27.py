"""Offline verification of released R3 measurements. Standard library only."""
from pathlib import Path
import os,sys,math,statistics,json,hashlib,runpy,re
def verify(root):
    if not __debug__:raise RuntimeError('Run without optimization')
    root=root.resolve(strict=True)
    read=lambda k:json.loads((root/k).read_bytes())
    sha=lambda k:hashlib.sha256((root/k).read_bytes()).hexdigest()
    manifest=(root/'SHA256SUMS').read_text('utf8').splitlines()
    for line in manifest:
        value,rel=line.split('  ',1)
        assert (root/rel).resolve().is_relative_to(root)and sha(rel)==value,rel
    plans=read('plan.json');trainer=read('optimization.json');course=read('course-plan.json');grading=read('grading.json')
    assert plans['backbone']==sha('upstream.json')and plans['course']==sha('course-plan.json')and plans['exam']==sha('exam.json')
    assert trainer['parent']==sha('plan.json')and trainer['fit']==sha('source/train27.py')and trainer['model']==sha('source/suffix27.py')
    assert grading['plan']==sha('plan.json')and grading['driver']==sha('source/eval27.py')
    for name,h in plans['scripts'].items():assert sha('source/'+name)==h
    assert read('r3-build.json')['patch']==sha('r3.patch')and plans['engine']==read('r3-build.json')['digest']
    upfront=read('upstream.json');assert len(upfront['tensors'])==52
    assert 4419905408==upfront['bytes']==sum(math.prod(t['shape'])*2 for t in upfront['tensors'].values())
    assert all(t['length']==math.prod(t['shape'])*2 for t in upfront['tensors'].values())
    a=read('capture-check.json');assert a['equal']and a['on']['index']==a['off']['index']and a['on']['n']==4
    diagnostic=read('diagnostic.json')
    assert len(diagnostic['rows'])==4 and all(q['native']==q['full']['top'] and q['full']['overlap']>=15 for q in diagnostic['rows'])
    assert len(diagnostic['gradients'])==9 and min(diagnostic['gradients'].values())>0
    assert course['audit']==sha('auditions.json') and course['driver']==sha('source/mix27.py')
    assert len(course['supervised'])==176 and len({q['id']for q in course['supervised']})==176
    used=read('teacher-review.json')['teachers'];auds=read('auditions.json');pool=read('teaching-tasks.json')['cases']
    assert len(pool)==64 and sum(course['authors'].values())==64
    assert sum(a['selected']for a in used.values())==51 and len({q for m in used.values()for q in m['selected_tasks']})==51
    charges=auds['request_bounds'][-1]
    assert charges['ceiling_reserved']<=5 and charges['requests']==sum(q['requests']for k,q in auds['stages'].items()if k.startswith('deepseek-'))
    assert read('audition-plan.json')['task']==sha('teaching-tasks.json') and read('parallel-plan.json')['prior']==sha('audition-plan.json')
    for t,v in used.items():
        k=auds['stages'][t+'-strict'];assert set(v['selected_tasks'])<=set(k['ids'])<=set(pool)
        assert len(k['ids'])==k['accepted']==v['strict'] and k['n']==64
    teach=read('teacher-overlap.json');sets={}
    for tag in ('original','complete'):
        obj=read('student/'+tag+'.json')
        assert len(obj['rows'])==64 and {z['id']for z in obj['rows']}==set(pool)
        assert len(obj['engine_usage'])==sum(len(z['requests'])for z in obj['rows'])
        assert obj['config']['binding']==read('exports/'+tag+'.json')['binding']
        sets[tag]={z['id']for z in obj['rows']if z['accepted']}
        assert len(sets[tag])==teach[tag]
    for key,v in teach['teachers'].items():
        z=set(auds['stages'][key+'-strict']['ids'])
        assert z-sets['original']==set(v['only_teacher'])and sets['original']-z==set(v['only_student'])
        assert set(v['used_on_recovered'])==(set(used[key]['selected_tasks'])-sets['original'])&sets['complete']
    assert sets['complete']-sets['original']==set(teach['gains'])
    scores=read('fit.json');terms=read('train-capture.json')
    assert scores['parameters']==454656 and terms['receipt']['n']==len(terms['lengths'])==176
    assert terms['complete_tokens']==sum(map(sum,terms['lengths']))and terms['last_tokens']==sum(k[-1]for k in terms['lengths'])
    assert all(len(v)==q['assistant_segments']-q['exclude_earliest']for v,q in zip(terms['lengths'],course['supervised']))
    for tag,x in scores['variants'].items():
        assert len(x['logs'])==44 and [v['step']for v in x['states']]==trainer['checks']
        assert all(sum(row['tokens']for row in x['logs'][k:k+22])==terms['complete_tokens'if tag=='complete'else'last_tokens']for k in (0,22))
        assert x['choice']==min(x['states'],key=lambda v:(v['dev']['nll'],v['step']))
        assert len(x['gradients'])==9 and all(min(gs)>0 for gs in x['gradients'].values())
    same=read('parity.json')
    assert same['equal']and all(same['controls']['base'][k]==same['controls']['original'][k]for k in ('scores','results','cache','outputs','mask'))
    lock=read('export-lock.json');assert lock['rules']==sha('grading.json')and lock['fit']==sha('fit.json')
    for k,h in lock['snapshots'].items():
        n='exports/'+k+'.json';assert sha(n)==h
        x=read(n);assert len(x['tensors'])==9 and x['bytes']==42336256
        if k!='original':assert x['choice']==scores['variants'][k]['choice']
        for name,row in x['tensors'].items():
            assert row['base_error']<.012 and (row['original']==row['deployed'])==(k=='original')
            assert row['original']==read('exports/original.json')['tensors'][name]['original']
    vals=read('exam.json');records=vals['cards'];keys={q['id']:q for q in vals['retention']}
    assert len(records)==64 and len(keys)==16 and not {x['subject']for x in pool.values()}&{x['subject']for x in records.values()}
    norm=lambda v:re.sub(r'\s+',' ',v.strip(' .\t\r\n*_'+chr(96)+'"').casefold())
    for i,order in enumerate(plans['arms']):
        for t in order:
            data=read('transfer/'+str(i)+t+'.json');history={}
            for x in data['rows']:
                id=x['id'];mode=x['mode']
                if id in keys:
                    assert not x['actions']and mode=='retention';expected=keys[id]['target'];seen=True
                else:
                    card=records[id];j=card['target']if mode!='changed'else 1-card['target']
                    assert x['target']==j
                    expected=card['values'][j];live=mode in ('lookup','changed')
                    if mode=='lookup':history[id]=set()
                    if live:
                        wanted=['search_notes','search_sources'][j]
                        assert x['correct_first']==(x['first']==wanted)
                        for call in x['actions']:
                            if call['valid']:
                                n=['search_notes','search_sources'].index(call['operation'])
                                assert call['reply']==card['records'][n];history[id].add(n)
                        seen=j in history[id]
                    else:assert not x['actions'];seen=True
                assert seen==x['observed']and x['exact']==(norm(x['answer'])==norm(expected))
                assert x['success']==(seen and x['exact']and x['stop']=='stop')
    report=runpy.run_path(str(root/'results27.py'))['analyze'](root)
    assert report==read('results.json') and report['executions']==672 and report['first_request_matches']==208
    assert runpy.run_path(str(root/'signals27.py'))['isolate'](root)==read('signals.json')
    app=read('app-results.json')
    for t in ['original','complete']:
        raw=read('desktop/'+t+'.json');assert len(raw['rows'])==5 and raw['config']['binding']==read('exports/'+t+'.json')['binding']
        receipts=[]
        for k,v in raw['rows'].items():
            y=app[k];e,=v['events'];receipts.extend(c['engine']for c in e['calls'])
            assert y['answer']==e['final'] and y['stop']==e['stop']and y['wall']==e['wall_s']and y['effects']==e['changed']
            if y['grade']:assert y['scope']and e['stop']=='end_turn'
        assert receipts==raw['usage']
    post=read('postflight.json')
    assert post['ordinary_unchanged']and post['reserve_unchanged']and post['ordinary_restored']and not post['research_servers']
    assert read('launcher-check.json')['binding']==read('exports/complete.json')['binding']
    assert sha('explorer.html')==read('ui.json')['sha256']
    return dict(study_files=len(manifest),training_dialogues=176,trainable=scores['parameters'],teacher_subjects=32,
        transfer_subjects=64,responses=672,desktop=10,lookup={t:q['lookup']['success'] for t,q in report['metrics'].items()})
if __name__=='__main__':print(verify(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent))
