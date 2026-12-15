"""Isolated, text-only, stock-device measurements. No change to the installed Qwen profile."""
from paths13 import *
import stock12 as stock,bench12 as b,contextlib,statistics
OUTDIR=H/'measured'
stock.ROOT_BENCH=OUTDIR
OUTDIR.mkdir(exist_ok=True)
for n in (4096,32768,131072):
    source=PRE/'measure'/(str(n)+'.txt.gz')
    target=OUTDIR/source.name
    if not target.exists():shutil.copyfile(source,target)
    assert sha(source)==sha(target)
STOCK=APP/'runtime/rustingstrata.exe'
def settings(kind):
    return {'release2':(STOCK,2048,0),'release4':(STOCK,4096,0),'base2':(H/'original.exe',2048,0),
     'static2':(H/'phase.exe',2048,0),'static4':(H/'phase.exe',4096,0),
     'recover':(H/'phase.exe',4096,2048),'dynamic':(H/'phase.exe',4096,2048),
     'compact':(H/'phase.exe',4096,512)}[kind]
def budget():
    if (H/'pause').exists():raise RuntimeError('Paused')
    stock.available()
def serve(folder,kind,fixed=False):
    path,chunk,small=settings(kind)
    stock.EXE=path
    stock.CACHE=folder.parent/(folder.name+'-cache')
    cache=stock.CACHE/'rusting_strata';cache.mkdir(exist_ok=False,parents=True)
    # Inherit only the pinned runtime's compiled CUDA kernels. Every process starts with an empty learned placement profile.
    for p in (ROOT/'work/qop2/cache/rusting_strata').glob('*.cubin'):
        target=cache/p.name
        try:os.link(p,target)
        except OSError:shutil.copyfile(p,target)
    for key in ('RS_PHASE_SMALL','RS_PHASE_MIN','RS_PHASE_TEST_PRESSURE'):
        os.environ.pop(key,None)
    if small:
        os.environ['RS_PHASE_SMALL']=str(small)
        os.environ['RS_PHASE_MIN']='3072'
    if kind=='recover':os.environ['RS_PHASE_TEST_PRESSURE']='1'
    return stock.instance(folder,chunk=chunk,fixed=fixed,capacity=512)
def phases(folder):
    text=(folder/'stderr.log').read_text(encoding='utf8',errors='replace')
    records=[]
    for line in text.splitlines():
        if 'PHASE13 'in line:
            s=line.split('PHASE13 ',1)[1]
            row={'event':s.split(' ')[0]}
            for k,v in re.findall(r'(\w+)=([^\s]+)',s):
                row[k]=int(v)if v.isdigit()else float(v) if re.fullmatch(r'\d+\.\d+',v)else v
            records.append(row)
    return records
def send(z,tag,messages,cap=160,reset=False):
    budget()
    z['count']=z.get('count',0)+1
    y=b.query(z,tag,messages,cap,reset=reset,index=z['count'])
    y['arm']=z['folder'].name
    y['messages']=len(messages)
    save(z['folder']/(tag+'.json'),y)
    return y
def primer(z):
    return send(z,'primer',[dict(role='user',content='Write the names of all days of the week in order. Output nothing else.')],12,True)
def longpair(z,docs,size,index=1):
    msg=b.full(docs[size]);name=str(size)+'-'+str(index)
    x=send(z,'cold'+name,msg,160,True)
    assert x['prompt_tokens']==size and x['input_count']==size and x['cache']==0
    msg+=[dict(role='assistant',content=x['answer']),dict(role='user',content=b.FOCUS)]
    y=send(z,'warm'+name,msg,50,False)
    assert y['cache']>=size-8,(size,y['cache'])
    return x,y,msg+[dict(role='assistant',content=y['answer'])]
def append_sequence(z,messages,docs):
    # Additional material, different from the first record and with a real superseding decision.
    doc=b.doc.documents()
    pad=doc[115000:135800].split('\n')[1:-1]
    assert not any('EMBER-714'in s or 'TULIP-528'in s or 'KITE-963'in s for s in pad)
    pad.insert(len(pad)//3,'Signed correction H44 supersedes the Linden Ridge bridge survey code. Its new signed code is SABLE-486. Other clearances remain in force.')
    note='Read the extension of the archive. A signed correction in it overrides the earlier entry.\n'+'\n'.join(pad)+'\nWhich codes are now in force for Copper Quay, Linden Ridge and Hawthorn Pier, in that order? Give just the three codes.'
    msgs=messages+[dict(role='user',content=note)]
    r=send(z,'extension',msgs,70)
    assert r['cache']>=4096 and r['input_count']>=3072
    msgs+=[dict(role='assistant',content=r['answer']),dict(role='user',content='Which signed correction revised the bridge code and which older code did it replace? Give the correction ID and the old code only.')]
    v=send(z,'recall-after-switch',msgs,64)
    assert v['cache']>=r['prompt_tokens']-8
    return r,v
def drill(z,data):
    primer(z)
    a,c,msg=longpair(z,data,4096)
    d,e=append_sequence(z,msg,data)
    f,g,_=longpair(z,data,4096,2)
    return [a,c,d,e,f,g]
def gate(folder,kind):
    history=phases(folder)
    save(folder/'phases.json',history)
    print('Transitions',kind,[(x['event'],x.get('new'),x.get('slots0'),x.get('slots'),x.get('total_ms'))for x in history],flush=True)
    if kind in ('dynamic','compact'):
        assert sum(v['event']=='in'for v in history)==3 and sum(v['event']=='out'for v in history)==3
        assert all(v['slots']>v['slots0']for v in history if v['event']=='out')
    if kind=='recover':
        assert any(v['event']=='skip'and v.get('reason')=='postcheck'for v in history)
        assert not any(v['event']=='in'for v in history)
def probe(group,conditions):
    data=b.documents()
    with stock.reserve(group)as root:
        for arm in conditions:
            with serve(root/arm,arm)as z:
                if arm in ('release2','base2','recover'):
                    primer(z);longpair(z,data,4096)
                else:drill(z,data)
            gate(root/arm,arm)
            print('Space MiB',shutil.disk_usage(H).free//2**20,flush=True)
if __name__=='__main__':probe(sys.argv[1],sys.argv[2:])
