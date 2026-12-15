"""Isolated controls for the exact write path, receipt and negative cases."""
from install10 import *
import tasks10,grade8,judge10,scope10
def negative_tests():
    lead='What is the score? '
    act='Put a summary in report.txt.'
    no=['Do not edit anything. '+act,'Never '+act,'If I ask later, '+act,'Preview only. '+act,
        'If the score is known, '+act,'I said "'+act+'"','> '+act, '\x60\x60\x60\n'+act+'\n\x60\x60\x60', 'What does this mean? “'+act+'”',
        'Put a report in ../report.txt.', 'Put a report in docs/report.txt.', 'Put a report in output.txt.exe.',
        'Put a report in report.txt if I approve.',act+' Wait.',act+' Do not save anything.',act+' Put a summary in notes.txt.',
        'Could you put a summary in report.txt?', 'Explain how to put a summary in report.txt.', 'Put the answer in a sentence.',
        'Maybe '+act,'Put a report in NUL.txt.', 'Put a report in report.txt.bak.', 'Put a summary in report.txt, but wait for me.',
        'A note says: '+act,'Read this note: \x60Put a summary in x.txt.\x60','Put a summary in report.txt only after approval.']
    no += [act+' Without editing any files.',act+' Without adding a file.',act+' Without my permission.',act+' Without making changes.']
    assert not [(x,scope10.named(lead+x))for x in no if scope10.named(lead+x)]
    for word in ['rounding','truncating','dividing','converting']:
        assert scope10.named(lead+act+' Compute it without '+word+' the value.')=='report.txt'
    yes=[tasks10.TASKS['02']['prompts'][0],lead+act,lead+'Please put a short report into item.md.',lead+'Put the updated table in rows.csv.',lead+'Put a working helper in \x60calc.py\x60.']
    assert [scope10.named(x)for x in yes]==['paired.py','report.txt','item.md','rows.csv','calc.py']
    return len(no),len(yes)+4
def control(root):
    neg,pos=negative_tests()
    with tempfile.TemporaryDirectory()as d:
        w=Path(d)/'work';w.mkdir()
        import importlib.util
        spec=importlib.util.spec_from_file_location('tested_scope',root/SCOPE)
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        env=dict(QWEN_HOME=d,QWEN_TURN_TRIAL='1')
        from unittest.mock import patch
        prompt=tasks10.TASKS['02']['prompts'][0]
        def ev(k='alpha',text=prompt):
            return dict(hook_event_name='UserPromptSubmit',session_id='fixture',prompt_id=k,cwd=str(w),submitted_prompt=text)
        def write(k='alpha',name='paired.py',tool='write_file',nested=False):
            v=dict(ev(k),hook_event_name='PreToolUse',tool_name=tool,tool_input=dict(file_path=str(w/name),content='sample'))
            if nested:v.update(tool_name='tool_call',tool_input=dict(name=tool,arguments=v['tool_input']))
            return v
        def held(e):return mod.run(e).get('hookSpecificOutput',{}).get('permissionDecision')=='deny'
        with patch.dict(os.environ,env):
            assert 'Only paired.py' in mod.run(ev())['hookSpecificOutput']['additionalContext']
            for p in ('someone.py','../paired.py','history/paired.py'):
                assert held(write(name=p))
            for name in ('edit','replace','save_memory','mcp__local-notes__save_note'):
                assert held(write(tool=name))
            assert mod.run(write())=={}and held(write())
            mod.run(ev('nested'));assert mod.run(write('nested',nested=True))=={}
            mod.run(ev('exists'));(w/'paired.py').write_text('mine',encoding='utf8')
            assert held(write('exists'))and (w/'paired.py').read_text()=='mine'
            mod.run(ev('refuse',prompt+' Please do not edit anything.'));assert held(write('refuse'))
            os.environ['QWEN_TURN_TRIAL']='0'
            assert 'informational' in mod.run(ev('old'))['hookSpecificOutput']['additionalContext']and held(write('old'))
    return dict(negative_phrases=neg,positive_phrases=pos,scope_checks=12)
def rejected(root):
    sys.path.insert(0,str(root))
    import guest10,check10
    out={}
    for p in sorted((H/'runs').glob('02*.json')):
        v=read(p)['events'][0]
        steps=[s for s in grade8.calls(v) if s['name']=='write_file'and 'assessment' in s['error']]
        assert steps
        seen={}
        for z in steps:
            src=z['args']['content']
            key=digest(src.encode())
            if key in seen:continue
            try:check10.parse_source(src,'pair_exact');old=True
            except ValueError:old=False
            tests=judge10.cases()['02']
            result=guest10.run(src,'pair_exact',tests)
            more=src+'\n\ndef extra(a,b):\n    return pair_exact(a,iter(b))\n'
            backup=guest10.run(more,'extra',tests[:7]+[dict(x,iterator=False)for x in tests[:7]])
            seen[key]=dict(previously_supported=old,primary=result,supplemental=backup)
        out[p.stem]=dict(attempts=len(steps),unique=seen)
    for mod in ['_X = print(2)','_X = sum([1])','_X = object(2)','_X = object.attr','_X = open("test")']:
        try:guest10.parse_source(mod+'\ndef sample(x): return x','sample')
        except ValueError:pass
        else:raise AssertionError('Unexpected top-level operation')
    return out
if __name__=='__main__':
    root=STAGE if sys.argv[1]=='stage'else TRIAL
    v=control(root);print(v)
    res=rejected(root)
    for name,s in res.items():print(name,s['attempts'],[(x['previously_supported'],x['primary']['passed'],x['supplemental']['passed']) for x in s['unique'].values()])
    save(OUT/(sys.argv[1]+'-scope.json'),dict(tests=v,rejected=res,plugin=sha(root/SCOPE),guest=sha(root/GUEST)))
