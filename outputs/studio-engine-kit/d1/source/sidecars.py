"""Control export. Form reversible Q8 views over the unchanged quantized model.
One uses original bytes at exact zero. The other re-encodes independently from BF16."""
from match import *
from collections import Counter
def hf(k):
    x=k.split('.')
    return 'model.language_model.layers.'+x[1]+'.'+{'attn_k':'self_attn.k_proj','attn_q':'self_attn.q_proj','attn_v':'self_attn.v_proj',
     'attn_output':'self_attn.o_proj','ssm_out':'linear_attn.out_proj','ffn_gate_shexp':'mlp.shared_expert.gate_proj',
     'ffn_down_shexp':'mlp.shared_expert.down_proj'}[x[2]]+'.weight'
def packed(x):
    u=x.reshape(-1,32)
    s=np.abs(u).max(axis=1,keepdims=True)/127
    q=np.rint(u/np.where(s>0,s,1)).clip(-127,127).astype('i1')
    return np.concatenate((s.astype('<f2').view('u1'),q.view('u1')),axis=1).tobytes()
def main():
    root=ROOT/'exports'
    patch=lookup(ROOT/'match.json')
    assert patch['verified']
    order=patch['order']
    info={};bind={}
    for v in ('noop','roundtrip'):(root/v).mkdir(exist_ok=True,parents=True)
    with (root/'noop/side.q8').open('wb')as a, (root/'roundtrip/side.q8').open('wb')as b:
        for row in meta['rows']:
            k=row['name']
            if row['layer']not in range(32,40):continue
            try:name=hf(k)
            except KeyError:continue
            assert row['encoding']=='Q8_0'
            shape=row['shape_gguf'][::-1]
            if k in patch['checked']:source=ROOT/'rebased'/(name+'.bf16')
            elif row['layer']>=36:source=bf(name)
            else:source=ROOT/'bf16'/(name+'.bf16')
            data=tofloat(np.fromfile(source,dtype='<u2')).reshape(shape)
            if 'ssm_out'in k:data=data.reshape(2048,32,128)[:,order,:].reshape(shape)
            with (original/'models'/sorted(PIN['shards'])[row['shard']-1]).open('rb')as f:
                f.seek(row['byte_offset_in_shard']);ref=f.read(row['byte_span_including_padding'])
            restored=q8(ref).reshape(shape)
            n=float(np.linalg.norm(restored))
            source_error=float(np.linalg.norm(restored-data))/n
            assert source_error<.015,(k,source_error)
            new=packed(data);changed=int(np.count_nonzero(np.frombuffer(new,'u1')!=np.frombuffer(ref,'u1')))
            assert len(ref)==len(new)and a.tell()==b.tell()and a.tell()%32==0
            bind[k]=dict(offset=a.tell(),span=len(ref),dims=row['shape_gguf'],ty=8)
            info[k]=dict(bytes=len(ref),changed=changed,native=file_hash(source),ref=hashlib.sha256(ref).hexdigest(),new=hashlib.sha256(new).hexdigest(),
                   from_stock_reconstruction=source_error,relative_to_deployed=float(np.linalg.norm(q8(new).reshape(shape)-restored))/n)
            a.write(ref);b.write(new)
    assert len(info)==30
    hashes={}
    for v in ('noop','roundtrip'):
        save(root/v/'binding.json',dict(format='same-layout-gguf-v1',source='side.q8',tensors=bind))
        hashes[v]=file_hash(root/v/'side.q8')
    rec=dict(exported=len(info),total_bytes=sum(r['bytes']for r in info.values()),different_bytes=sum(r['changed']for r in info.values()),
        description='Q8_0 only. Preserve original bytes for zero change or separately encode absmax/127 and nearest-even values from the BF16 reconstruction. No optimizer step. Fused Q5 and all routed expert tensors remain deployed.',sha=hashes,matrices=info)
    save(ROOT/'sidecars.json',rec)
    print('export',len(info),rec['total_bytes'],rec['different_bytes'])
if __name__=='__main__':main()
