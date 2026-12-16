"""Add two untouched BF16 blocks of the same pinned release. No remote Python code is loaded."""
from base28 import *
import upstream27 as u,concurrent.futures
def run():
    assert read(OLD/'upstream.json')['revision']==PIN
    index,files=u.get_index()
    h={};regions={};WEIGHTS.mkdir(parents=True,exist_ok=True)
    for k,f in index.items():
        if not k.startswith((vertex(36),vertex(37))):continue
        if f not in h:h[f]=u.read_header(files[f])
        pos,table=h[f];t=table[k];a,b=t['data_offsets']
        assert t['dtype']=='BF16' and b-a==2*math.prod(t['shape'])
        regions[k]=dict(shape=t['shape'],source=f,start=pos+a,length=b-a)
    assert len(regions)==48
    def load_range(k):
        d=regions[k];f=d['source'];p=checkpoint(k)
        u.fetch('https://huggingface.co/'+HF+'/resolve/'+PIN+'/'+f,p,d['start'],d['length'],files[f]['size'])
        d['sha256']=sha(p)
        if d['length']>100000000:print(k,d['length'],flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:list(pool.map(load_range,sorted(regions,key=lambda k:-regions[k]['length'])))
    all_weights=dict(read(OLD/'upstream.json')['tensors'],**regions)
    save(OUT/'upstream.json',dict(source=HF,revision=PIN,additional=len(regions),additional_bytes=sum(x['length']for x in regions.values()),
      bytes=sum(x['length']for x in all_weights.values()),tensors=all_weights,prior=sha(OLD/'upstream.json')))
    print(len(all_weights),'tensors',now(),flush=True)
if __name__=='__main__':run()
