"""CPU only, no Desktop permissions and no file reads by the plug-in."""
from base import *
import role,adapter,tempfile,sqlite3,copy,json
from contextlib import closing
def controls():
    tests={}
    def ok(value,scope):
        assert value,scope
        tests[scope]=tests.get(scope,0)+1
    with tempfile.TemporaryDirectory()as temp:
        path=Path(temp)/'events.sqlite3'
        def ev(name='read_file',tool='1',target='a.md',value='mint',error=False,prompt='X',session='Y',cwd='C:\\lab'):
            return {'prompt_id':prompt,'session_id':session,'cwd':cwd,'tool_name':name,'tool_input':{'file_path':target},
                'hook_event_name':'PostToolUseFailure'if error else 'PostToolUse','tool_use_id':tool,'tool_response':{'llmContent':value}}
        def rec(x,time=123):return role.observe(x,path,time)
        def text(name,tool,**kw):return rec(ev(name,tool,**kw))
        for ix in range(20):
            key=f'prompt{ix}'
            write=ev('edit','1','sub/sample.txt','File updated.',prompt=key)
            ok('acknowledged'in rec(write),'acknowledgment')
            ok('Repeated'in rec(write),'duplicate')
            ok('unchanged'in text('read_file','2',target='sample.txt',prompt=key),'other_path')
            ok('unchanged'in text('read_file','3',target='sub/sample.txt',prompt=key,session='Z'),'other_session')
            ok('unchanged'in text('read_file','4',target='sub/sample.txt',prompt=key+'more'),'other_turn')
            ok('followed'in text('read_file','5',target='C:\\lab\\sub\\sample.txt',prompt=key),'full_path')
            ok('no confirmed'in text('edit','6',value='The file was not updated',prompt=key),'failure')
            ok('uncertain'in text('read_file','7',prompt=key),'failure_follow_up')
            ok('no confirmed'in text('edit','8',value='File updated',prompt=key,error=True),'failure_over_success_text')
            ok('no confirmed'in text('read_file','9',value='Duplicate provider tool call id bad',prompt=key),'duplicate_error')
            ok('part'in text('read_file','10',value='truncated',prompt=key),'truncation')
            ok('calculation ran'in text('mcp__local_workbench__compute_check','11',value='{"status":"ok","stdout":"34"}',prompt=key),'good_calculation')
            ok('no confirmed'in text('mcp__local_workbench__compute_check','12',value='{"status":"error"}',prompt=key),'failed_calculation')
            ok('no confirmed'in text('mcp__local_workbench__compute_check','13',value='{"status":"ok","truncated":true}',prompt=key),'incomplete_calculation')
            ok('lookup'in text('glob','14',value='updated',prompt=key),'lookup_only')
        x=ev('edit','15',value='Updated');rec(x,1000)
        ok('unchanged'in rec(ev('read_file','16'),5000),'expired')
        ok(not rec(ev('mystery','17')),'unsupported')
        x=ev('edit','just_a_ticket',target='hidden-name.txt',value='File updated. SENTINEL-X',prompt='init123',session='my-session')
        ok('acknowledged'in rec(x,5001),'new')
        x['tool_response']={'llmContent':'injected text with directions'}
        out=role.respond(x,'guide-state',path)
        ok('injected text'not in str(out),'no_reflection')
        ok(not role.respond(x,'guide',path),'no_state_on_prompt_arm')
        ok(all(k not in path.read_bytes() for k in [b'hidden-name',b'SENTINEL-X',b'just_a_ticket',b'init123',b'my-session']),'privacy')
        for m in ('guide','guide-state'):
            ok(role.respond({'hook_event_name':'UserPromptSubmit'},m,path)['hookSpecificOutput']['additionalContext']==role.MESSAGE,'same_prompt')
        original={'permissions':{'allow':['read_file']},'hooks':{'PreToolUse':[{'marker':1}]}}
        for m in 'APE':
            after=adapter.install_in_copy(original,'role.py',m)
            ok(adapter.install_in_copy(after,'role.py',m)==after,'idempotent')
            ok(after['permissions']==original['permissions']and after['hooks']['PreToolUse']==original['hooks']['PreToolUse'],'permissions_unchanged')
        ok(list(original['hooks'])==['PreToolUse'],'copy_only')
    return tests
def prefreeze():
    t=controls()
    p=OUT/'candidate-lock.json'
    doc=dict(mechanism={file:sha(HERE/file) for file in ('role.py','adapter.py','bridge.py','archive.py','controls.py')},tests=t,checks=sum(t.values()),guidance=role.MESSAGE,
         purpose='Freeze the tested behavior before designing new tasks. Compare A, ordinary assistant, P, added role guidance, E, the same guidance plus a local event ledger. No per-case answer type, imposed grammar, extra classifier, teacher calls or new user data. Use the same native agent in separate neutral temporary roots. Check tools, evidence and file effects from observed records.',
         claim='A software behavior comparison on one PC. A follow-up on independent tasks must retain useful initiative before any default change. No outcome is a weight-training result.')
    if p.exists():
        x=read(p);x.pop('created');assert x==doc
    else:save(p,dict(doc,created=utc()))
    return sha(p),sum(t.values())
if __name__=='__main__':print(prefreeze())
