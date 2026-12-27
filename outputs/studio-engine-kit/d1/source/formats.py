"""GGUF adapter and numeric readers used in the earlier local lineage studies."""
import io,struct
import numpy as np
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
def q4k(buf):
    b=np.frombuffer(buf,dtype='u1').reshape(-1,144)
    d=b[:,:4].copy().view('<f2').astype('f');sc=b[:,4:16]
    a=np.hstack([sc[:,:4]&63,(sc[:,8:]&15)|((sc[:,:4]>>6)<<4)])
    m=np.hstack([sc[:,4:8]&63,(sc[:,8:]>>4)|((sc[:,4:8]>>6)<<4)])
    x=b[:,16:].reshape(len(b),4,32)
    codes=np.stack([x&15,x>>4],axis=2).reshape(-1,8,32).astype('f')
    return ((d[:,:1]*a)[:,:,None]*codes-(d[:,1:]*m)[:,:,None]).reshape(-1,512)
def q8(buf):
    d=np.frombuffer(buf,'u1').reshape(-1,34)
    return d[:,:2].copy().view('<f2').astype('f')*d[:,2:].view('i1').astype('f')
def tofloat(x):
    return (x.astype('<u4')<<16).view('<f4')
def bfloat(x):
    # Round IEEE FP32 to nearest, ties to even.
    z=np.ascontiguousarray(x,'<f4').view('<u4')
    return ((z+0x7fff+((z>>16)&1))>>16).astype('<u2')
