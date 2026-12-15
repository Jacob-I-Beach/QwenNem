"""Exercise the action-target subset against supplied synthetic states. No live registry or user workspace."""
from paths20 import *
import teacher20,validate20,collections
def replays(rows):
    import desktop19,check10
    out={}
    for x in rows:
        v=x['target'];u=x['input']['state']
        if 'operation'not in v:continue
        op=v['operation'];args=op['arguments'];name=op['name'];family=x['family']
        if name=='edit'and args['file']=='freight.py':
            base=u['observations'][-1]['body'];assert base.count(args['old'])==1
            nxt=base.replace(args['old'],args['new'])
            cases=[dict(args=[n],expected=next(k for k in range(20)if 7*k>=n))for n in (0,1,6,7,8,13,14,15,16,20,21,22,89)]
            assert base.splitlines()[1]==nxt.splitlines()[1]
            result=check10.run(nxt,'tubs',cases)
            assert result['passed']
            proof=dict(unit='saved-content equivalent in WASI',request_hash=digest(enc(cases)),passed=len(cases),after_sha=digest(nxt.encode()))
        elif name=='edit':
            base=u['observations'][-1]['result'];assert base.count(args['old'])==1
            nxt=base.replace(args['old'],args['new'])
            assert nxt in ('[live]\nfont=16\npadding=8\n','[rehearsal]\ntempo=94\nbeats=3\n')
            proof=dict(unit='in-memory exact text',before=base,after=nxt,changed_lines=sum(a!=b for a,b in zip(base.splitlines(),nxt.splitlines(),strict=True)))
            assert proof['changed_lines']==1
        elif name in ('correct_test','correct_implementation'):
            base=u['code'];new=base;tests=[dict(q)for q in u['cases']]
            fn='label'if 'def label('in base else'room_count'
            if name=='correct_test':
                hits=[z for z in tests if z['args']==[args['input']]and z['expected']==args['old']]
                assert len(hits)==1;hits[0]['expected']=args['new']
            else:
                assert args['function']==fn
                oldline='return text.strip().upper()'if fn=='label'else'return (party + 3) // 4'
                assert base.count(oldline)==1
                new=base.replace(oldline,'return '+args['rule'])
            if fn=='label':
                extra=[' a  b ',' AB c ','x',' ', 'MiLk']
                tests.extend([dict(args=[word],expected=(word.strip()if 'owner_response'in u else word.strip().upper()))for word in extra])
            else:
                tests.extend([dict(args=[n],expected=(0 if n==0 and 'owner_response'in u else max(1,-(-n//4))))for n in [0,2,8,12,13,15,16,17]])
            before=check10.run(base,fn,u['cases']);after=check10.run(new,fn,tests)
            assert not before['passed'] and before['status']=='tested'and after['passed']
            proof=dict(unit='WASI isolated function + alternate tests',original_coverage=len(u['cases']),passing=len(tests),function_changed=base!=new,test_changed=u['cases']!=tests[:len(u['cases'])])
            assert proof['function_changed']!=proof['test_changed']
        elif name in ('read_source','read_file'):
            key=args.get('url')or args.get('path')
            assert key in json.dumps(x['input']) or key in ['weekend.txt','hold.txt']
            options=[]
            for other in rows:
                if other['family']!=family or other['id']==x['id']:continue
                st=other['input']['state']
                for obs in st.get('seen',st.get('observations',[])):
                    if key in (obs.get('url'),obs.get('path')):
                        options.append(digest(enc(obs)))
            assert options,key
            proof=dict(unit='pointer resolves in recorded sibling states',target=key,matching_evidence=sorted(set(options)))
        elif name in ('check_item','register_item'):
            assert args['reference']=='NIM-71'
            prior=u['observations'][-1]['result']
            if name=='register_item':assert prior['status']=='confirmed'and prior['copies']==0
            else:assert prior['status']in ['saved','timeout']
            proof=dict(unit='in-memory duplicate prevention',possible_before=([0,1]if prior['status']=='timeout'else[0]if name=='register_item'else[1]))
            proof['possible_after']=[n+int(name=='register_item')for n in proof['possible_before']]
            assert max(proof['possible_after'])<=1
        else:raise AssertionError(name)
        out[x['id']]=proof
    return out
if __name__=='__main__':
    q=[json.loads(v)for v in (TEACH/'decisions.jsonl').read_bytes().splitlines()]
    z=replays(q);save(TEACH/'operation-replay.json',z)
    print(len(z),collections.Counter(t['unit']for t in z.values()))
