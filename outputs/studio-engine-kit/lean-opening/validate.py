"""Use the recorded synthetic observations only. No network, model, secrets, or local profile needed."""
import json
from pathlib import Path
here=Path(__file__).resolve().parent
def read(n):
    return json.loads((here/(n+'.json')).read_bytes())
def main():
    parts=read('parts')
    assert len(parts)==4
    for k,p in parts.items():
        assert p['direct']==38 and p['skills']==13 and len(p['changed'])==11
        values=p['counts']
        for r in values.values():
            assert r['all_tools']==sum(r[x]for x in ['file_and_shell','questions_and_wait','plan_goal','discovery','desktop','view_artifact','services'])
            assert r['all']==sum(r[x]for x in ['all_tools','studio_context','core','skills','deferred','scope','prompt_and_frame'])
        a,b,c,d=[values[arm]['all']for arm in ['standard','tools','names','joint']]
        assert a-d==(a-b)+(a-c)
        assert a-d==(4195 if 'qwen' in k else 4738)
        print(k,a,'to',d)
    old,new=read('turns')
    for trial in [old,new]:
        assert len(trial)>=3
        for t,code,who in zip(trial,['COPPER-73','COPPER-73','COPPER-73, MINT-28'],['Inkling','Qwen','Inkling']):
            assert who in t['family'] and t['delivery']==code
            assert len(t['requests'])==1
        for t in trial:
            engine_ms=0
            for r in t['requests']:
                assert r['meter']==r['input'] and r['direct']==38 and 0<=r['reused']<=r['input']
                assert r['effort']=='high'
                engine_ms+=r['prefill_ms']+r['decode_ms']
            assert engine_ms<=1000*t['seconds']+100
        print('three turns (s)',round(sum(r['seconds']for r in trial[:3]),2))
    assert old[2]['requests'][0]['reused']==0 and new[2]['requests'][0]['reused']==12288
    cache=read('cache')
    assert 0<cache['witness']['changed_declaration']<4096<cache['witness']['first_difference']
    for group,hits in [('state1',[0,4096,4096,4096,0]),('state2',[0,0])]:
        r=cache['checks'][group]
        assert [a['hit'] for a in r]==hits
        assert all(a['finish']=='stop'and a['correct']and a['actual']==a['expected']for a in r)
    actions=read('actions')
    for name,rows in actions['records'].items():
        assert len(rows)==24
        for arms in ['full','compact']:
            r=[v for v in rows if v['arm']==arms]
            assert len(r)==12 and [v['id']for v in r]==[t[0]for t in actions['references']]
            assert all(v['input']>=v['reused']and v['generated']>0 and v['ms']>0 for v in r)
            assert all(not v['glob_ok'] or (v['id']=='record' and v['names']==['glob']) for v in r)
            correct=sum(v['ok']for v in r)
            accepted=sum(v['ok']or v['glob_ok']for v in r)
            print(name,arms,'strict',correct,'locating allowed',accepted,'seconds',round(sum(v['ms']for v in r)/1000,2))
    data=(here/'index.html').read_text('utf8').split('const data=',1)[1].split(';\nconst $=',1)[0]
    assert json.loads(data)=={'actions':actions,'parts':parts,'turns':[old,new]}
    final=read('application')
    assert final['temporary_files_after_close']==0
    assert final['identity_confirmed'] and 'studio_environment'in final['tool_names']
    assert final['model_file_unchanged'] and final['settings_unchanged']
    print('Checked the four opening profiles, all first decisions, negative controls and live receipts.')
if __name__=='__main__':main()
