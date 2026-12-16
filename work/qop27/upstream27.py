"""Obtain only the last two blocks and head. All input bytes pinned and range-checked."""
from base27 import *
import requests,concurrent.futures,zipfile
from map26 import get_index
from ancestry26 import read_header
TEACHERS={
 'qwen':('Qwen3-4B-Instruct-2507','a06e946bb6b655725eafa393f4a9745d460374c9',2889514080,'5bde5e9d883622acb02bf77fe7dcbc56a8b9a9ad4be78a72ca23a532658b4ecb'),
 'ministral':('Ministral-3-3B-Instruct-2512','7564922f37fa5bbb62b87f09a55c12f1f91d7a6a',2473653536,'8f208f4a8785aa1bdd8b506e36b036ac60c7f7a7fb144e3353781c74c58a33db')}
def fetch(url,path,first,n,size,expect=None):
    if path.exists():
        assert path.stat().st_size==n and (not expect or sha(path)==expect)
        return
    tmp=path.with_suffix('.part')
    done=tmp.stat().st_size if tmp.exists()else 0
    for j in range(6):
        if done==n:break
        try:
            end=min(n,done+(64<<20))
            with requests.get(url,headers={'Range':f'bytes={first+done}-{first+end-1}','Accept-Encoding':'identity'},stream=True,timeout=(15,95))as req:
                assert req.status_code==206 and req.headers.get('Content-Range')==f'bytes {first+done}-{first+end-1}/{size}',(req.status_code,req.headers.get('Content-Range'))
                with tmp.open('ab')as f:
                    for block in req.iter_content(1<<19):f.write(block)
                done=tmp.stat().st_size;assert done==end
            if done==n:break
            return fetch(url,path,first,n,size,expect)
        except (requests.RequestException,AssertionError)as e:
            done=tmp.stat().st_size if tmp.exists()else 0
            print(path.name,'retry',j,done,type(e).__name__,str(e)[:45]if isinstance(e,AssertionError)else'',flush=True)
            time.sleep(1+j)
    assert done==n and (not expect or sha(tmp)==expect),path.name
    tmp.replace(path)
def upstream():
    WEIGHTS.mkdir(exist_ok=True)
    ix,files=get_index()
    headers={};needed={};checks={}
    for name,file in ix.items():
        if not name.startswith((vertex(38),vertex(39),'lm_head.','model.language_model.hyper_connection_mixer.')):continue
        if file not in headers:headers[file]=read_header(files[file])
        pos,tab=headers[file];q=tab[name]
        assert q['dtype']=='BF16'
        a,b=q['data_offsets'];assert b-a==math.prod(q['shape'])*2
        needed[name]=dict(shape=q['shape'],source=file,start=pos+a,length=b-a)
    assert len(needed)==52
    def job(pair):
        k,v=pair;file=v['source'];p=WEIGHTS/(k+'.bf16')
        fetch('https://huggingface.co/'+HF+'/resolve/'+PIN+'/'+file,p,v['start'],v['length'],files[file]['size'])
        if p.stat().st_size>50*2**20:print('loaded',k,p.stat().st_size,now(),flush=True)
        return k,dict(v,sha256=sha(p))
    with concurrent.futures.ThreadPoolExecutor(max_workers=3)as r:
        for k,v in r.map(job,sorted(needed.items(),key=lambda x:-x[1]['length'])):checks[k]=v
    for i in [38,39]:
        for k in [base26.mixer(i),base26.shared(i)]:
            sample=read(OLD/'layout.json')['projections'][k]
            name=sample['official'];a=checks[name];p=WEIGHTS/(name+'.bf16')
            with p.open('rb')as f:
                f.seek(sample['offset']-a['start'])
                assert digest(f.read(2*160*a['shape'][1]))==sample['hf_digest']
    save(OUT/'upstream.json',dict(repo=HF,revision=PIN,source_index=sha(PRE/'index.json'),bytes=sum(v['length']for v in checks.values()),tensors=checks,
        checked_slices=4,scope='Full raw BF16 tensors fetched by byte range at a pinned revision, S38/S39 and output. File digests are local fingerprints. Four sampled rows bands cross-checked with R2.'))
    print('Loaded',len(checks),now(),flush=True)
def teacher(key):
    loc=H/'teachers';loc.mkdir(exist_ok=True)
    name,commit,size,checksum=TEACHERS[key]
    file=name+'-Q5_K_M.gguf'
    fetch(f'https://huggingface.co/unsloth/{name}-GGUF/resolve/{commit}/{file}',loc/file,0,size,size,checksum)
    print('Checked',file,now(),flush=True)
def executable():
    p=H/'cpu.zip';h='ac4bc027dd63c53e43baf0f9eedaeeedafc0e4abe71e482c0443bbc22fc500c6'
    if not p.exists():
        r=requests.get('https://github.com/ggml-org/llama.cpp/releases/download/b13358/llama-b13358-bin-win-cpu-x64.zip',timeout=60)
        assert r.status_code==200 and digest(r.content)==h,r.status_code
        p.write_bytes(r.content)
    assert sha(p)==h
    dest=H/'llamacpu'
    with zipfile.ZipFile(p)as z:
        for f in z.namelist():
            assert (dest/f).resolve().is_relative_to(dest.resolve())
            if f.endswith(('.dll','llama-server.exe','.txt')):z.extract(f,dest)
    exe=next(dest.rglob('llama-server.exe'))
    save(OUT/'teachers.json',dict(candidates=TEACHERS,runtime='ggml-org/llama.cpp b13358 win-cpu-x64',archive=h,server=sha(exe)))
    print('CPU tools ready',now(),flush=True)
if __name__=='__main__':
    if '--teachers'in sys.argv:
        executable()
        for key in TEACHERS:teacher(key)
    else:upstream()
