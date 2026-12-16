"""Validate publisher identities and compare SC117's published adapter against GGUF-aligned BF16 slices.
No adapter is added to the deployed model. Handles little-endian GGUF v3."""
from base26 import *
import requests,struct,io
import math16 as m
import numpy as np
SC='SC117/Qwen4-35B-A3B-abliterated-UD-GGUF'
UP='unsloth/Qwen4-35B-A3B-GGUF'
OFF='Qwen/Qwen4-35B-A3B'
PINS={SC:'e5ee965b0e90036a224b01b8106a34608f6bf99c',UP:'3260a77d6f04ad2a5b227b1915b6a1d148140fad',OFF:'c93e56b88723044caa5fb44d752795e41f7a0cc8'}
def grab(repo,item,offset,size,key):
    fn=H/'slices'/key
    if not fn.exists():
        url='https://huggingface.co/'+repo+'/resolve/'+PINS[repo]+'/'+item['rfilename']
        for i in range(3):
            try:
                with requests.get(url,headers={'Range':f'bytes={offset}-{offset+size-1}'},timeout=45,stream=True)as q:
                    assert q.status_code==206 and q.headers.get('Content-Range')==f'bytes {offset}-{offset+size-1}/{item["size"]}',q.status_code
                    b=q.content;assert len(b)==size
                fn.parent.mkdir(parents=True,exist_ok=True);fn.write_bytes(b);break
            except Exception:
                if i==2:raise RuntimeError('Range read failed for '+key) from None
                time.sleep(1)
    assert fn.stat().st_size==size
    return fn.read_bytes()
def header(b):
    f=io.BytesIO(b);assert f.read(8)==b'GGUF\x03\x00\x00\x00'
    def number(sig):return struct.unpack('<'+sig,f.read(struct.calcsize('<'+sig)))[0]
    def txt():
        n=number('Q');assert n<=len(b);return f.read(n).decode()
    def val(t):
        if t==8:return txt()
        if t==9:
            k=number('I');n=number('Q')
            if k==8:
                for _ in range(n):
                    skip=number('Q');f.seek(skip,1)
            else:f.seek(struct.calcsize('<'+'BbHhIif?xxQqd'[k])*n,1)
            return None
        return number('BbHhIif?xxQqd'[t])
    n=number('Q');count=number('Q');meta={};index={}
    for _ in range(count):
        name=txt();meta[name]=val(number('I'))
    for _ in range(n):
        name=txt();sh=[number('Q')for _ in range(number('I'))];ty=number('I');off=number('Q')
        index[name]=dict(ggml=ty,shape=sh[::-1],offset=off)
    align=meta.get('general.alignment',32);base=(f.tell()+align-1)//align*align
    for v in index.values():v['offset']+=base
    return meta,index
def info(repo):
    f=H/(repo.split('/')[0]+'.json')
    if not f.exists():
        z=requests.get('https://huggingface.co/api/models/'+repo+'/revision/'+PINS[repo]+'?blobs=true',timeout=15).json()
        save(f,dict(sha=z['sha'],files=z['siblings']))
    v=read(f);assert v['sha']==PINS[repo];return v['files']
def main():
    sc=info(SC);official=info(OFF);files=info(UP)
    lora=next(z for z in sc if 'LoRA'in z['rfilename']);p=H/'P3.gguf'
    if not p.exists():
        b=requests.get('https://huggingface.co/'+SC+'/resolve/'+PINS[SC]+'/'+lora['rfilename'],timeout=80).content
        assert digest(b)==lora['lfs']['sha256'];p.write_bytes(b)
    assert sha(p)==lora['lfs']['sha256']
    b=p.read_bytes();meta,delta=header(b)
    assert len(delta)==156 and meta['adapter.lora.alpha']==2
    changed=sorted(k for k in IDX if IDX[k]['differs_from_stock'])
    assert set(delta)=={n+'.lora_'+u for n in changed for u in 'ab'}
    for n in changed:
        shape=IDX[n]['shape_gguf'][::-1];a,bx=[delta[n+'.lora_'+t]for t in 'ab']
        assert a['shape']==shape[:-2]+[2,shape[-1]]and bx['shape']==shape[:-1]+[2]and a['ggml']==bx['ggml']==1
    def factor(n,ab):
        x=delta[n+'.lora_'+ab];return np.frombuffer(b,dtype='<f2',count=math.prod(x['shape']),offset=x['offset']).reshape(x['shape']).astype('f')
    old=read(O/'Qwen4-weight-transfer/lineage.json')
    shas={x['rfilename'].split('/')[-1]:x['lfs']['sha256'] for x in sc if x['rfilename'].startswith('UD-IQ4_XS/')}
    assert shas=={k:v['sha256']for k,v in old['shards'].items()}
    sources={};checks={}
    for idx,f in enumerate(q for q in files if q['rfilename'].startswith('BF16/')):
        if idx==2:continue
        raw=grab(UP,f,0,12*2**20 if not idx else 131072,'header'+str(idx))
        hd,table=header(raw)
        print('BF16',idx,len(table),flush=True)
        for k,v in table.items():sources[k]=(idx,f,v)
    for i in [8,15,19,24,31,33,35,39]:
        for n in [shared(i),mixer(i)]:
            idx,z,v=sources[n];assert v['ggml']==30 and v['shape']==IDX[n]['shape_gguf'][::-1]
            # A fixed central band of output rows, across every input column.
            start=944;size=160;nc=v['shape'][1]
            raw=grab(UP,z,v['offset']+start*nc*2,size*nc*2,n+'.bin')
            x=(np.frombuffer(raw,'<u2').astype('<u4')<<16).view('<f4').reshape(size,nc)
            ref=m.weight(n)[start:start+size]
            mod=factor(n,'b')[start:start+size]@factor(n,'a')if n in changed else np.zeros_like(ref)
            edited=x+mod
            rel=lambda a:float(np.linalg.norm(a-ref)/np.linalg.norm(ref))
            diff=ref-x
            align=float((diff*mod).sum()/(mod**2).sum())if n in changed else None
            checks[n]=dict(rows=[start,start+size],raw_sha=digest(raw),shard=z['rfilename'],offset=v['offset']+start*nc*2,original=rel(x),with_delta=rel(edited),coefficient=align)
            print(n,round(rel(x),6),round(rel(edited),6),align,flush=True)
    z=dict(pins=PINS,files=shas,baseline_revision=old['revision'],adapter=dict(file=lora['rfilename'],sha=sha(p),bytes=len(b),pairs=len(changed),rank=2,alpha=2),changed=changed,
       sample=checks,official_safetensors_bytes=sum(x['size']for x in official if x['rfilename'].endswith('.safetensors')),
       details='The published delta is compared with matching BF16 GGUF slices. This does not establish full-model identity, routed expert numerical parity or HF tensor ordering. Never stack the published delta on the already edited baseline.')
    save(OUT/'lineage.json',z)
if __name__=='__main__':main()
