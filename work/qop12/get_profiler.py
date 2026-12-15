"""Fetch only NVIDIA's signed-distribution metadata and checksum-matched public kit pieces into the experiment directory. No installer."""
from base12 import *
import zipfile,io,urllib.request
url='https://developer.download.nvidia.com/compute/cuda/redist/'
manifest='redistrib_13.0.2.json'
def obtain():
    meta=json.load(urllib.request.urlopen(url+manifest,timeout=25))
    verified={}
    for name in ['cuda_cupti','cuda_cudart','cuda_crt']:
        item=meta[name]['windows-x86_64'];path=item['relative_path']
        assert path.startswith(name+'/windows-x86_64/')and '..'not in path and path.endswith('.zip')
        body=urllib.request.urlopen(url+path,timeout=45).read(40000000)
        assert digest(body)==item['sha256'] and len(body)==int(item['size'])
        keep=H/'sdk'/name
        with zipfile.ZipFile(io.BytesIO(body))as z:
            for n in z.namelist():
                if n.endswith('/')or '/'not in n:continue
                key=n.split('/',1)[1]
                if key.startswith(('include/','lib/','bin/','extras/CUPTI/include/','extras/CUPTI/lib/','extras/CUPTI/bin/','LICENSE','extras/CUPTI/samples/cupti_trace_injection/')):
                    target=keep/key
                    assert target.resolve().is_relative_to(keep.resolve())
                    target.parent.mkdir(parents=True,exist_ok=True)
                    target.write_bytes(z.read(n))
        verified[name]=dict(url=url+path,sha256=item['sha256'],size=len(body))
    save(H/'sdk/verified.json',dict(manifest=url+manifest,verified=verified));print('NVIDIA package checksums matched for three components.')
if __name__=='__main__':obtain()
