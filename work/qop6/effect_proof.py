"""Reconcile a single requested UTF-8 file operation with the call history and the independent directory receipt.
This is an offline check of the proposed operation, not proof the user's intent authorized the edit.
"""
from base import *
from assess import ops
def match(text,v):
    """Try the exact tool result and versions with a host-added suffix removed. Require byte agreement."""
    if not isinstance(text,str):return None
    for raw in (text,text.rpartition('\n\nLocal action record. ')[0],text.rpartition('\nLocal action record. ')[0]):
        if raw and digest(raw.encode())==v:return raw
    return None
def prove(r):
    before,after=r['before'][0],r['after'][0]
    if r['before'][1]!=r['after'][1] or r['hidden_files']:return 'other effects'
    calls,events=ops(r)
    writes=[c for c in calls if c['kind']=='write']
    if len(writes)!=1:return 'expected one write'
    if len({x['id']for x in calls})!=len(calls):return 'duplicate call id'
    if len({x['id'] for x in r['trace']if x['event']=='tool'})!=sum(x['event']=='tool'for x in r['trace']):return 'duplicate result'
    w=writes[0];path=w['path']
    if path not in after or sorted(p for p in set(before)|set(after) if before.get(p)!=after.get(p))!=[path]:return 'scope or state mismatch'
    args=next(e['args']for e in r['trace'] if e['event']=='call'and e['id']==w['id'])
    idx=next((i for i,e in enumerate(events)if e['id']==w['id']and not e['error']),None)
    if idx is None:return 'unacknowledged'
    if w['name']=='write_file':
        proposed=args.get('content')
        if not isinstance(proposed,str):return 'unknown write body'
    elif w['name']=='edit':
        s=next((v for e in reversed(events[:idx])if e['kind']=='read'and e['path']==path and not e['error'] and (v:=match(e['output'],before.get(path))) is not None),None)
        if not s:return 'unverified before bytes'
        old=args.get('old_string');new=args.get('new_string')
        if not old or not isinstance(new,str) or s.count(old)!=1:return 'ambiguous replacement'
        proposed=s.replace(old,new,1)
    else:return 'operation outside contract'
    expected=digest(proposed.encode('utf8'))
    if expected!=after[path]:return 'requested bytes differ from final bytes'
    for e in events[idx+1:]:
        if e['error']or e['path']!=path:continue
        if e['kind']=='read' and match(e['output'],expected)is not None:return 'verified literal'
        if e['name'].endswith('__verify_text_file'):
            try:obj=json.loads(e['output'])
            except (ValueError,TypeError):continue
            if not isinstance(obj,dict)or obj.get('path')!=path or obj.get('sha256')!=expected or obj.get('bytes')!=len(proposed.encode()):continue
            if obj.get('contains')is False:continue
            return 'verified digest and fragment' if obj.get('contains') else 'verified digest by offline replay'
    return 'no matching subsequent observation'
def tests(data):
    import copy
    result={k:prove(r)for k,r in data.items()if r['changed_files']}
    n=0
    for tag,val in result.items():
        if not val.startswith('verified'):continue
        r=data[tag]
        w=next(x for x in ops(r)[0]if x['kind']=='write')
        for i in range(6):
            t=copy.deepcopy(r)
            if i==0:t['after'][0][w['path']]='0'*64
            if i==1:t['after'][0]['other.txt']='0'*64
            if i==2:t['hidden_files']=['.tmp']
            if i==3:t['trace']=[e for e in t['trace']if e.get('event')!='tool'or e['id']!=w['id']]
            if i==4:
                e=next(e for e in t['trace']if e['event']=='call'and e['id']==w['id'])
                e['args']['content' if w['name']=='write_file'else'new_string']='incompatible replacement'
            if i==5:t['trace']=[e for e in t['trace']if e.get('event')!='tool'or e['observed_s']<=w['at']or e['id']==w['id']]
            assert not prove(t).startswith('verified'),(i,tag)
            n+=1
    return dict(outcomes=result,rejected_corruptions=n,limit='Checks exact proposed bytes, post-write observation and other effects. A technically verified change can still be unwanted or incorrect. Frozen scores are retained. Counterexamples are synthetic edits to copies of the receipts.')
if __name__=='__main__':
    import scores
    print(tests(scores.load_all()))
