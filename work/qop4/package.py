"""Assemble local research snapshot with offline replay. No inference."""
from tasks import *
import tempfile,zipfile,subprocess,sys
def collect():
    files={}
    def include(p,key=None):
        assert p.resolve().is_relative_to(ROOT) and p.is_file()
        assert p.stat().st_size<4000000
        files[key or p.relative_to(ROOT).as_posix()]=p.read_bytes()
    include(HERE/'README.md','README.md')
    include(ROOT/'outputs/Qwen4-routing-observer/LICENSE.md','LICENSE.md')
    for p in HERE.iterdir():
        if p.is_file() and p.suffix in ('.py','.html') and p.name not in ['package.py','roadmap.py','preview.py','qa.py','monitor.py']:include(p)
    for name in ['qop2/fixtures.py','qop2/run.py','qop2/inspect_probe.py','qop3/build_width.py','qop3/compile_width.py','qop2/build.py','qop2/observer.rs',
            'sv2/checker.py','sv2/receipt.py','sv3/guard.py','sv3/gate.py','sv3/fresh.py']:
        include(HERE.parent/name)
    for name in ['width-pilot/width.patch','width-pilot/build.json','width-pilot/anchors.json','protocol.json']:
        include(ROOT/'outputs/Qwen4-routing-observer'/name)
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and p.suffix.lower() in ('.json','.csv','.md','.html'):include(p)
    for k,v in files.items():
        if k.endswith('.py'):compile(v,k,'exec')
        if k.endswith('.json'):json.loads(v.decode('utf8'))
        if k.startswith('outputs/'):
            for x in (b'Users\\\\the user',b'C:/Users',b'Bearer ',b'Authorization',b'strata_api_key',b'reasoning_content'):
                assert x not in v,(x,k)
    files['sha256.json']=(json.dumps({k:digest(x)for k,x in sorted(files.items())},indent=2)+'\n').encode()
    return files
def release():
    data=collect()
    stage=HERE/'code.tmp'
    with zipfile.ZipFile(stage,'w')as z:
        for name,v in data.items():
            z.writestr(zipfile.ZipInfo(name,(2026,12,12,17,0,0)),v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(stage)as z:
        assert z.testzip() is None and len(z.namelist())==len(data)
        assert all((Path(tmp)/p).resolve().is_relative_to(Path(tmp).resolve()) for p in z.namelist())
        z.extractall(tmp)
        subprocess.run([sys.executable,'-S','-B','-X','utf8','work/qop4/independent.py'],cwd=tmp,timeout=40,check=True)
    dest=OUT/'research-kit.zip'
    stage.replace(dest)
    print(len(data),'files',dest.stat().st_size,'bytes',sha(dest))
if __name__=='__main__':release()
