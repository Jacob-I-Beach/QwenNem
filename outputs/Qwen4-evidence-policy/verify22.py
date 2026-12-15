"""Portable, offline audit. No user files, network, model or third-party packages needed. Use Python 3.10+."""
from pathlib import Path
import hashlib,json,sys,math,collections,itertools
def digest(b):return hashlib.sha256(b).hexdigest()
def audit(folder):
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    root=Path(folder).resolve(strict=True)
    def read(p):return json.loads((root/p).read_bytes())
    def sig(p):return digest((root/p).read_bytes())
    files=(root/'SHA256SUMS').read_text('utf8').splitlines()
    for line in files:
        h,name=line.split('  ',1)
        assert (root/name).resolve().is_relative_to(root) and h==sig(name),name
    protocol=read('protocol.json')
    inp=read('input.json');key=read('criteria.json')['tasks'];results=read('results.json');R=results['rows']
    assert len(key)==18 and len(R)==66 and [len(b)for b in protocol['schedule']]==[11]*6
    assert all(sig(n)==h for n,h in protocol['inputs'].items())
    assert all(sig('source/'+n)==h for n,h in protocol['sources'].items())
    assert sig('source/dependencies/qop21/policy21.py')==protocol['upstream']['policy21.py']
    assert sig('explorer.html')==read('ui.json')['sha256']
    assert read('ui.json')['remote_requests']==0 and len(read('ui.json')['views'])==14
    ordering=collections.Counter(''.join(q[-1]for b in protocol['schedule']for q in b if q.startswith(k)and q[-1]!='E')for k in key)
    assert len(ordering)==6 and all(n==3 for n in ordering.values())
    assert set(ordering)==set(map(''.join,itertools.permutations('HDS')))
    warm=0;totals=collections.Counter();maskcounts=[];fixed=set()
    def engine(block,kind):
        cfg=block['config'];assert cfg['engine']==protocol['dependencies']['qop18/study.exe']
        assert cfg['ctx']==135168 and cfg['cache_ram']==4096 and cfg['kv']=='q8' and cfg['slots']==963 and cfg['chunk']==2048
        assert cfg['policy']['frozen']==(kind!='main')
        assert cfg['flags_checked']==read('preflight.json')['ordinary']['flags']
        assert len(block['records'])==len(block['usage'])
        seen=set()
        for obs in block['records']:
            for step in ('before','prefilled','after'):
                v=obs[step];assert v['n']==963 and int(v['mask'],16).bit_count()==963
                seen.add(v['hash'])
                if kind!='main':fixed.add(v['hash'])
        if kind=='main':maskcounts.append(len(seen))
    def desktop(block,tags,tasks,data,kind):
        nonlocal warm
        assert block['tags']==tags and set(block['data'])==set(tags)
        engine(block,kind)
        ledger=[]
        for i,t in enumerate(tags):
            v=block['data'][t];e,=v['events'];cs=e['calls'];k=t[:2]
            assert v['live']and v['ticket']==t and not v['game']and not v['errors']
            assert e['engine_events']==len(cs)>0
            ledger.extend(x['engine']for x in cs)
            if i<2:warm+=1;continue
            assert v['initial']=={f:digest(value.encode())for f,value in tasks[k]['files'].items()}
            row=data[t]
            assert row['wall']==e['wall_s']and row['body']==e['final'].strip() and row['stop']==e['stop']
            assert row['cards']==e['cards'] and row['files']=={u:v['files'].get(u)for u in e['changed']}
            assert row['generated']==sum(x['engine']['completion_tokens']for x in cs) and row['requests']==len(cs)
            assert all(x['effort']==('xhigh'if row['high']else'none')for x in cs if x['phase']=='ordinary')
            assert row['tool_calls']==sum(z['event']=='call'for z in e['trace'])
            if row['delivered']:assert e['stop']in ('question','end_turn')and row['scope'] and row['substantive'] and e['wall_s']<=90.25
            if kind=='main':
                assert row['high']==(t[-1]=='H'or t[-1]in'SE' and k in ('64','65','66'))
                assert row['input_hash']==e['views'][0]['unmodified']
                if t[-1]!='E':assert row['structured']==row['signals']==row['held']==0
                assert row['clean']==(row['delivered']and not row['bad_claim'])
                if row['delivered']:assert row['saved']and row['needed_evidence']
            totals[kind]+=len(cs)
        assert ledger==block['usage']
    for i,order in enumerate(protocol['schedule']):
        tags=[str(91+i)+j for j in ('DH'if i%2 else'HD')]+order
        desktop(read(f'worker-{i}.json'),tags,inp,R,'main')
    assert all(v>1 for v in maskcounts)
    original={}
    for k in key:
        rows=[R[k+a]for a in ('HDS'if key[k]['change']=='none'else'HDSE')]
        assert len({r['shape']for r in rows})==len({r['schema']for r in rows})==1
        assert len({r['input_hash']for r in rows})==1
        assert R[k+'S']['served']==R[k+('H' if R[k+'S']['high']else'D')]['served']
        if len(rows)==4:assert R[k+'S']['served']==R[k+'E']['served']
    for group,arms in results['counts'].items():
        for a,x in arms.items():
            chosen=[t for t in key if group=='primary'or key[t]['change']==group or (group=='high_start' and R[t+'S']['high'])or(group=='direct_start'and not R[t+'S']['high'])]
            rr=[R[t+a]for t in chosen];assert x['n']==len(rr)
            for m in ['raw','substantive','delivered','clean','wall','requests','signals','tool_calls','held','scope','deadline']:
                assert math.isclose(sum(q[m]for q in rr),x[m]),(a,group,m)
            if group=='primary':original[a]=(x['delivered'],round(x['wall'],3))
    D=read('diagnosis/protocol.json');E=read('diagnosis/results.json')
    assert D['prior_digest']==sig('protocol.json')and D['reference']==sig('public-control.json')
    assert D['source']==sig('source/mechanism22.py')
    desktop(read('diagnosis/replays.json'),D['order'],D['jobs'],E['rows'],'replays')
    P=read('resolution/protocol.json')
    assert P['source']==sig('source/resolve22.py') and P['prior']==sig('protocol.json') and P['key']==sig('resolution/key.json')
    for f,order,kind in [('diagnosis/packet.json',D['sequence'],'packet'),('resolution/data.json',P['order'],'resolution')]:
        q=read(f);engine(q,kind);assert len(q['replies'])==len(q['usage'])==len(order)==16
        for tag,x,y in zip(order,q['replies'],q['usage']):
            assert tag==x['id'] and x['output']==y['completion_tokens']and x['cached']==y['cached_tokens']and x['input']==y['prompt_tokens']
        totals[kind]=len(order)
    assert len(fixed)==1 and warm==14
    assert len(read('resolution/review.json')['rows'])==16 and len(read('repetition.json')['adaptive'])==66
    v=read('postflight.json')
    assert v['original_profile_restored'].keys()>={'campaign','diagnosis','resolution'}
    assert v['closed_archive_matches']and v['ordinary']==read('preflight.json')['ordinary']and not v['live_study_processes']
    assert len(read('public-control.json')['derived'])==8 and read('public-control.json')['grid_sentinels']==12
    return dict(files=len(files),projects=len(key),native_adaptive=len(R),fixed_replays=len(E['rows']),primers=warm,nonprimer_calls=dict(totals),primary=original)
if __name__=='__main__':print(audit(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent))
