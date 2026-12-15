"""Opt-in Role Trial. Add one local saved-function check. The guide-only profile stays on its previous service."""
from pathlib import Path
import json,sys,os,sqlite3,contextlib,hashlib,time,secrets
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
import online8
from online8 import workbench
from local_notes import schema
import guest10
NAME='check_saved_function'
FULL=workbench.PREFIX+NAME
def props():
    c=dict(type='object',properties=dict(args={'type':'array','items':{}},expected={},iterator=dict(type='boolean',description='Pass the first argument as a one-pass iterator.')),required=['args','expected'],additionalProperties=False)
    return schema(NAME,'Run examples against a short, self-contained Python function in a saved workspace file. No changes. Current filename only. Supply 1 to 16 cases. JSON comparisons. Reports a file hash. Only the isolated Python guest executes the module, without a project mount or network.',dict(path={'type':'string','description':'Base filename only'},function={'type':'string'},cases=dict(type='array',items=c),scope_ticket=workbench.TICKET),['path','function','cases'])
@contextlib.contextmanager
def db():
    path=Path(os.environ['QWEN_HOME'])/'checker-receipts.sqlite3'
    with contextlib.closing(sqlite3.connect(path,timeout=3))as c,c:
        c.execute('CREATE TABLE IF NOT EXISTS tickets(id TEXT PRIMARY KEY, folder TEXT, born REAL, proof TEXT)')
        c.execute('DELETE FROM tickets WHERE born<?',(time.time()-180,))
        yield c
def signature(a):
    body={k:v for k,v in a.items()if k!='scope_ticket'}
    return hashlib.sha256(json.dumps(body,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def hook(ev):
    if ev.get('hook_event_name')!='PreToolUse' or os.environ.get('QWEN_TURN_TRIAL')!='1':return {}
    name=ev.get('tool_name')
    args=ev.get('tool_input')or{}
    nested=name=='tool_call'
    if nested:
        if not isinstance(args,dict):return {}
        name=args.get('name');args=args.get('arguments',{})
    if name!=FULL or not isinstance(args,dict):return {}
    wd=ev.get('cwd')
    if not isinstance(wd,str) or not Path(wd).is_absolute():return {}
    folder=Path(wd).resolve(strict=True)
    if not folder.is_dir():return {}
    ticket=secrets.token_hex(22)
    with db()as c:c.execute('INSERT INTO tickets VALUES(?,?,?,?)',(ticket,str(folder),time.time(),signature(args)))
    changed=dict(args,scope_ticket=ticket)
    if nested:changed=dict(ev['tool_input'],arguments=changed)
    return dict(hookSpecificOutput=dict(hookEventName='PreToolUse',updatedInput=changed))
HINT='A mismatch may come from the program, the test or an unclear requirement. Compare this input with the original request before proposing a change.'
def enrich(result,tests):
    import copy
    new=copy.deepcopy(result)
    if new.get('status')=='tested'and new.get('passed')is False:
        for entry in new['cases']:
            i=entry['case']-1
            if not entry['passed']and 0<=i<len(tests):
                t=tests[i]
                entry.update(args=t['args'],expected=t['expected'],first_arg_iterator=bool(t.get('iterator')))
        new.update(review=HINT)
    return new

def check(args):
    ticket=args.get('scope_ticket')
    if not isinstance(ticket,str)or len(ticket)!=44:raise ValueError('There is no verified workspace for this request.')
    with db()as c:
        r=c.execute('SELECT folder,proof FROM tickets WHERE id=?',(ticket,)).fetchone()
        if not r or r[1]!=signature(args):raise ValueError('The checked workspace or request changed.')
        c.execute('DELETE FROM tickets WHERE id=?',(ticket,))
    result=guest10.public_check(args.get('path'),args.get('function'),args.get('cases'),Path(r[0]))
    return enrich(result,args['cases'])
def main():
    if sys.argv[1:]==['--hook']:
        print(json.dumps(hook(json.load(sys.stdin.buffer))));return
    if os.environ.get('QWEN_TURN_TRIAL')=='1':
        ordinary=workbench.call
        def invoke(name,args):return check(args)if name==NAME else ordinary(name,args)
        workbench.TOOLS.append(props())
        workbench.call=invoke
    online8.main()
if __name__=='__main__':main()
