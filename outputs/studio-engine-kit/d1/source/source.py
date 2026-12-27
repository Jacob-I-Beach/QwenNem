"""Fetch only the pinned BF16 tensor ranges needed for a deeper local research path."""
from inventory import *
import struct,concurrent.futures,requests
repo=upper['source'];rev=upper['revision']
extra=ROOT/'bf16';extra.mkdir(exist_ok=True)
old=W/'qop26'
index=json.loads((old/'index.json').read_bytes())['weight_map']
doc=json.loads((old/'Qwen.json').read_bytes());files={x['rfilename']:x for x in doc['files']}
assert doc['sha']==rev=='c93e56b88723044caa5fb44d752795e41f7a0cc8'
assert repo=='Qwen/Qwen4-35B-A3B'
assert file_hash(old/'index.json')==json.loads((O/'Qwen4-student-r3/upstream.json').read_bytes())['source_index']
def fetch(f,pos,num):
    size=files[f]['size']
    assert 0<=pos<pos+num<=size and '/' not in f
    for trial in range(4):
        try:
            with requests.get('https://huggingface.co/'+repo+'/resolve/'+rev+'/'+f,headers={'Range':f'bytes={pos}-{pos+num-1}','Accept-Encoding':'identity'},stream=True,timeout=(12,90))as r:
                if r.status_code!=206 or r.headers.get('Content-Range')!=f'bytes {pos}-{pos+num-1}/{size}':raise ValueError((r.status_code,r.headers.get('Content-Range')))
                b=r.raw.read(num+1)
                if len(b)==num:return b
                raise IOError(len(b))
        except Exception as e:
            if trial==3:raise IOError((f,pos,num,type(e).__name__))from None
            time.sleep(1+2*trial)
def build():
    got={}
    headers={}
    for k,f in index.items():
        if not k.startswith(tuple(f'model.language_model.layers.{j}.' for j in range(32,36))):continue
        if f not in headers:
            head=(old/'slices'/(f[:11]+'.meta')).read_bytes()
            n=struct.unpack('<Q',head[:8])[0]+8
            if n>len(head):head=(old/'slices'/(f[:11]+'.long')).read_bytes()
            assert n<=len(head) and fetch(f,0,n)==head[:n],f
            headers[f]=(n,json.loads(head[8:n]))
        n,header=headers[f];t=header[k]
        a,b=t['data_offsets']
        assert b-a==2*math.prod(t['shape'])and t['dtype']=='BF16'
        got[k]=dict(shape=t['shape'],source=f,start=n+a,length=b-a)
    assert len(got)==96,len(got)
    print('checked tensor map',len(got),'bytes',sum(v['length']for v in got.values()),flush=True)
    def acquire(k):
        item=got[k];dest=extra/(k+'.bf16')
        tmp=dest.with_suffix('.partial')
        if not dest.exists():
            written=tmp.stat().st_size if tmp.exists()else 0
            with tmp.open('ab')as stream:
                while written<item['length']:
                    n=min(item['length']-written,32*1024**2)
                    b=fetch(item['source'],item['start']+written,n)
                    stream.write(b);written+=n
                    if n==32*1024**2 and written%(256*1024**2)==0:print(time.strftime('%X'),k[28:51],written//2**20,flush=True)
            tmp.rename(dest)
        assert dest.stat().st_size==item['length']
        item['sha256']=file_hash(dest)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
        list(pool.map(acquire,sorted(got,key=lambda k:-got[k]['length'])))
    manifest=dict(stock=repo,revision=rev,range_checks='Every header matched pinned metadata. HTTP 206 and exact Content-Range and length checked for each range. SHA-256 values are local fingerprints, not complete publisher shard hashes.',extra=got)
    (ROOT/'stock32.json').write_text(json.dumps(manifest,indent=2),'utf8')
    print('Complete',len(got),flush=True)
if __name__=='__main__':build()
