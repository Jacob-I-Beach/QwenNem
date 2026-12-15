"""Conservative version checks for disposable, single-session, ordinary text files only.
This experiment never queries the live user profile. This hook cannot grant tool permission.
"""
import sys,json,hashlib,sqlite3,os,re,stat,time
from pathlib import Path
from contextlib import closing
def h(v):return hashlib.sha256(v.encode('utf8')).hexdigest()
def block(reason):
    return {'hookSpecificOutput':dict(hookEventName='PreToolUse',permissionDecision='deny',permissionDecisionReason=reason)}
def path_for(root,ev,arg):
    root=Path(root).resolve(strict=True)
    cwd=Path(ev['cwd']).resolve(strict=True)
    if root!=cwd:return None
    p=Path(arg)
    if '..'in p.parts:return None
    if not p.is_absolute():p=cwd/p
    if not p.is_relative_to(root)or p.suffix.casefold()not in {'.ini','.txt','.cfg','.md','.csv','.toml'}:return None
    walk=root
    for part in p.relative_to(root).parts:
        if ':'in part or part.startswith('.'):return None
        walk=walk/part
        if walk.is_symlink()or(walk.exists()and getattr(walk.lstat(),'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024)):return None
    return p if p.resolve().is_relative_to(root)else None
def read(p):
    if not p.is_file()or p.stat().st_size>256*1024:return None
    data=p.read_bytes()
    if b'\x00'in data:return None
    return data.decode('utf8')
def pair(before,after):
    a=before.splitlines(True);b=after.splitlines(True)
    if len(a)!=len(b):return None
    changed=[(i,h(u),h(v))for i,(u,v)in enumerate(zip(a,b)) if u!=v]
    if len(changed)!=1:return None
    i,x,y=changed[0]
    if a.count(a[i])!=1 or b.count(b[i])!=1:return None
    # Match one uniquely identifiable line with its ordinal and both hashes.
    return [i,x,y]
def propose(name,old,a):
    if name=='write_file':
        target=a.get('content')
        return target if isinstance(target,str)else None
    x,y=a.get('old_string'),a.get('new_string')
    if not isinstance(x,str)or not x or not isinstance(y,str)or old.count(x)!=1:return None
    return old.replace(x,y,1)
def rev(ev,db,root):
    kind=ev.get('hook_event_name');sid=ev.get('session_id');pid=ev.get('prompt_id')
    if not (sid and pid):return {}
    key=h(sid);pkey=h(sid+':'+pid)
    with closing(sqlite3.connect(db,timeout=3))as con,con:
        con.execute('CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT)')
        def get(k):return json.loads((con.execute('SELECT v FROM meta WHERE k=?',(k,)).fetchone()or['null'])[0])
        def put(k,v):con.execute('INSERT OR REPLACE INTO meta VALUES(?,?)',(k,json.dumps(v)))
        if kind=='UserPromptSubmit':
            prompt=ev.get('submitted_prompt')or ev.get('prompt')or''
            if isinstance(prompt,str):put('undo'+pkey,bool(re.search(r'(?i)^\s*(?:please\s+)?(?:undo|revert|roll back)\b',prompt)))
            return {}
        n=ev.get('tool_name');a=ev.get('tool_input')or{}
        if not isinstance(a,dict):return {}
        if n=='tool_call':n=a.get('name');a=a.get('arguments')or{}
        if n not in ('read_file','edit','write_file','replace') or not isinstance(a,dict):return {}
        path=a.get('file_path',a.get('path',''))
        if not isinstance(path,str)or not path:return {}
        p=path_for(root,ev,path)
        if not p:return {}
        token=h(key+os.path.normcase(str(p)))
        call=ev.get('tool_use_id')or ev.get('tool_call_id')
        if not call:return {}
        ticket=h(pkey+call)
        state=get(token)or{}
        if kind=='PostToolUse'and n=='read_file':
            r=ev.get('tool_response')or{}
            if not isinstance(r,dict)or r.get('error')or r.get('isError')or 'limit'in a or 'offset'in a:return {}
            s=r.get('llmContent')
            if isinstance(s,str):
                value=read(p)
                if value is not None and s.replace('\r\n','\n')==value.replace('\r\n','\n'):
                    state.update(seen=h(value),read_turn=pkey);put(token,state)
                elif not s.startswith('Wasted call'):
                    state.update(seen='unconfirmed');put(token,state)
            return {}
        if n=='read_file':return {}
        if kind=='PostToolUse':
            change=get(ticket)
            if not change:return {}
            put(ticket,None)
            if change['target']!=token:return {}
            v=read(p)
            if v is not None and h(v)==change['after']:
                state.update(last=change,seen=h(v));put(token,state)
            return {}
        if kind!='PreToolUse':return {}
        undo=get('undo'+pkey)
        if not state.get('seen'):
            if undo:return block('No matching verified edit in this conversation. Do not invent an earlier value.')
            if p.exists():return block('Read the exact existing file first. No verified base version for this edit.')
            return {}
        old=read(p)
        if old is None or h(old)!=state['seen']:
            return block('This file changed since the last confirmed view. The edit was not applied. Read the current version and check whether the requested field conflicts before doing anything else.')
        new=propose(n,old,a)
        if new is None or old==new:
            return block('Cannot establish a single distinct replacement on the current version. Check the target before deciding whether another operation is needed.')
        delta=pair(old,new)
        if undo:
            prev=state.get('last')or{}
            same=h(old)==prev.get('after')and h(new)==prev.get('before')
            line=prev.get('line')
            inverse=bool(delta and line and delta==[line[0],line[2],line[1]])
            if not (same or inverse):
                return block('This is not the verified inverse of the last change. Preserve later work and ask if the target has changed.')
        put(ticket,dict(target=token,before=h(old),after=h(new),line=delta))
        return {}
if __name__=='__main__':
    ev=json.load(sys.stdin.buffer)
    try:r=rev(ev,sys.argv[1],Path(sys.argv[2]).read_text(encoding='utf8'))
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error):
        r=block('Cannot confirm the local file state. No change was authorized by this check.')if ev.get('hook_event_name')=='PreToolUse'and ev.get('tool_name') in ('edit','replace','write_file')else{}
    print(json.dumps(r))
