"""Compare the full six overlapping edited tensors against the deployed Q8_0/Q4_K rows.
Reconstruct stock plus P3 in BF16 from pinned BF16. No write to any source."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
from inventory import *
from formats import *
def lookup(f):return json.loads(f.read_bytes())
def save(f,obj):f.write_bytes((json.dumps(obj,indent=2)+'\n').encode())
P3=W/'qop26/P3.gguf'
def mapping(k):
    return 'model.language_model.layers.'+k.split('.')[1]+'.'+{'ssm_out':'linear_attn.out_proj.weight','ffn_down_shexp':'mlp.shared_expert.down_proj.weight','ffn_down_exps':'mlp.experts.down_proj'}[k.split('.')[2]]
def preflight():
    prev=lookup(O/'Qwen4-student-r2/lineage.json')
    assert file_hash(P3)==prev['adapter']['sha']
    raw=P3.read_bytes();h,table=header(raw)
    rows=[v for v in meta['rows']if v['differs_from_stock']]
    assert sorted(v['name']for v in rows)==prev['changed']and len(rows)==78
    assert h['adapter.lora.alpha']==2 and len(table)==156
    for x in rows:
        name=x['name'];s=x['shape_gguf'][::-1]
        a,b=[table[name+'.lora_'+key] for key in ('a','b')]
        assert a['shape']==s[:-2]+[2,s[-1]] and b['shape']==s[:-1]+[2]
    return prev,raw,table,rows
def match():
    prev,raw,table,rows=preflight()
    d=lookup(ROOT/'stock32.json');path=ROOT/'rebased';path.mkdir(exist_ok=True)
    assert d['revision']==upper['revision']
    base=ROOT/'bf16'
    records={}
    order=list(range(0,32,2))+list(range(1,32,2))
    assert order==lookup(O/'Qwen4-student-r2/layout.json')['projections']['blk.24.ssm_out.weight']['gguf_from_hf']
    inverse=np.argsort(order)
    def dot(a,b):return float(np.einsum('ij,ij->',a,b,dtype='float64',optimize=False))
    for x in rows:
        if x['layer']<32:continue
        k=x['name'];hf=mapping(k)
        dest=path/(hf+'.bf16')
        f=base/d['extra'][hf].get('file',hf+'.bf16')
        dims=x['shape_gguf'][::-1]
        assert dims==d['extra'][hf]['shape'] and file_hash(f)==d['extra'][hf]['sha256']
        count=256 if len(dims)==3 else 1
        width=dims[-1];amount=2048*width
        assert dims[-2]==2048
        def factor(key):
            y=table[k+'.lora_'+key]
            return np.frombuffer(raw,dtype='<f2',offset=y['offset'],count=math.prod(y['shape'])).reshape(y['shape']).astype('f')
        a,b=factor('a'),factor('b')
        source=original/'models'/sorted(PIN['shards'])[x['shard']-1]
        lines=[]
        with f.open('rb')as fp,source.open('rb')as native,dest.open('wb')as out:
            native.seek(x['byte_offset_in_shard'])
            for i in range(count):
                mat=tofloat(np.frombuffer(fp.read(2*amount),'<u2')).reshape(2048,width)
                if '.ssm_out.'in k:mat=mat.reshape(2048,32,128)[:,order,:].reshape(2048,-1)
                if x['encoding']=='Q4_K':
                    ref=q4k(native.read(amount*144//256))
                else:
                    assert x['encoding']=='Q8_0'
                    ref=q8(native.read(amount*34//32)).reshape(2048,width)
                delta=b[i]@a[i]if count>1 else b@a
                assert np.isfinite(delta).all()
                change=ref-mat
                joined=bfloat(mat+delta);diff=ref-tofloat(joined)
                if '.ssm_out.'in k:joined=joined.reshape(2048,32,128)[:,inverse,:].reshape(2048,-1)
                out.write(joined.tobytes())
                lines.append([dot(change,change),dot(diff,diff),dot(change,delta),dot(delta,delta),dot(ref,ref)])
            assert fp.read(1)==b'' and native.tell()==x['byte_offset_in_shard']+x['byte_span_including_padding']
        z=np.array(lines);ss=z.sum(0)
        row=dict(name=hf,bytes=dest.stat().st_size,sha256=file_hash(dest),matrices=count,closer=int((z[:,1]<z[:,0]).sum()),
                 coefficient=ss[2]/ss[3],before=math.sqrt(ss[0]/ss[-1]),after=math.sqrt(ss[1]/ss[-1]),
                 worst_gain=float(np.min((np.sqrt(z[:,0])-np.sqrt(z[:,1]))/np.sqrt(z[:,-1]))))
        print(k,round(row['before'],6),round(row['after'],6),round(row['coefficient'],4),row['closer'],count,flush=True)
        records[k]=row
    assert len(records)==6 and sum(r['matrices']for r in records.values())==516
    out=dict(source=upper['revision'],adapter_sha256=file_hash(P3),mapped_pairs=len(rows),total_affected=len(rows),slice='32 through 39',
             checked={k:v for k,v in records.items()},order=order,verified=all(r['closer']==r['matrices']and abs(r['coefficient']-1)<.15 for r in records.values()))
    save(ROOT/'match.json',out)
if __name__=='__main__':
    if sys.argv[1]=='check':print('header',len(preflight()[-1]))
    else:match()
