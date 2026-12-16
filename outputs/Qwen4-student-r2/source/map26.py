"""Map trained directions to official checkpoint coordinates. No remote modeling code and no model uploads."""
from base26 import *
import lineage26 as lin
import numpy as np,struct
def target(k):
    lay=k.split('.')[1]
    return 'model.language_model.layers.'+lay+'.'+{'ffn_down_shexp':'mlp.shared_expert.down_proj.weight','attn_output':'self_attn.o_proj.weight','ssm_out':'linear_attn.out_proj.weight'}[k.split('.')[2]]
def get_index():
    import requests
    items={v['rfilename']:v for v in lin.info(lin.OFF)}
    index=H/'index.json';name='model.safetensors.index.json'
    if not index.exists():index.write_bytes(requests.get('https://huggingface.co/'+lin.OFF+'/resolve/'+lin.PINS[lin.OFF]+'/'+name,timeout=20).content)
    blob=hashlib.sha1(b'blob '+str(index.stat().st_size).encode()+b'\x00'+index.read_bytes()).hexdigest()
    assert blob==items[name]['blobId']
    return read(index)['weight_map'],items
def get_raw(k,idx,items):
    key=target(k);f=items[idx[key]];tag=f['rfilename'][:11]
    h=lin.grab(lin.OFF,f,0,65536,tag+'.meta')
    size=struct.unpack('<Q',h[:8])[0]
    if size+8>len(h):h=lin.grab(lin.OFF,f,0,size+8,tag+'.long')
    t=json.loads(h[8:8+size])[key]
    assert t['dtype']=='BF16'and t['shape']==IDX[k]['shape_gguf'][::-1]
    start=t['data_offsets'][0]+size+8+944*2*t['shape'][1]
    b=lin.grab(lin.OFF,f,start,160*2*t['shape'][1],'hf-'+k+'.bin')
    return np.frombuffer(b,dtype='<u2').reshape(160,-1),start
def match(native,up):
    if np.array_equal(native,up):return [0],native.shape[1]
    assert native.shape[1]==4096
    ref={digest(up[:,128*j:128*j+128].tobytes()):j for j in range(32)}
    assert len(ref)==32
    ids=[ref[digest(native[:,j*128:j*128+128].tobytes())]for j in range(32)]
    assert sorted(ids)==list(range(32))and np.array_equal(native,up.reshape(160,32,128)[:,ids,:].reshape(160,-1))
    return ids,128
def align():
    idx,items=get_index();evidence={}
    parts=[v for v in lin.info(lin.UP)if v['rfilename'].startswith('BF16/')]
    table={k:(f,v) for i,f in enumerate(parts[:2])for k,v in lin.header((H/'slices'/('header'+str(i))).read_bytes())[1].items()}
    for k in targets():
        f,v=table[k];width=v['shape'][1];off=v['offset']+944*2*width
        raw=lin.grab(lin.UP,f,off,160*2*width,k+'.bin')
        view=np.frombuffer(raw,dtype='<u2').reshape(160,width)
        up,origin=get_raw(k,idx,items)
        perm,size=match(view,up);print(k,'group',size,'ids',perm[:7],flush=True)
        evidence[k]=dict(official=target(k),shard=idx[target(k)],offset=origin,rows=[944,1104],block_width=size,gguf_from_hf=perm,
            gguf_digest=digest(raw),hf_digest=digest(up.tobytes()),matched=True)
    save(OUT/'layout.json',dict(revision=lin.PINS[lin.OFF],index=sha(H/'index.json'),projections=evidence))
if __name__=='__main__':align()
