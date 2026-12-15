"""Build and verify portable local receipts. No export of settings or user files."""
from common import *
import zipfile,tempfile,sys,subprocess
def kit():
    files={}
    def put(p,rel=None):
        assert p.is_file() and p.resolve().is_relative_to(ROOT) and p.stat().st_size<5*1024*1024
        files[rel or p.relative_to(ROOT).as_posix()]=p.read_bytes()
    put(HERE/'README.md','README.md')
    put(ROOT/'outputs/Qwen4-routing-observer/LICENSE.md','LICENSE.md')
    # Preserve the exact helper source required by the locked hashes. No profile or compiler files.
    for name in read(OUT/'protocol.json')['source']:put(ROOT/name)
    for name in ['audit.py','late.py','transfer.py','teach.py','score.py','finish.py','probe.py','display.py','board.html','ui.py',
                 'sensitivity.py','review.py','menu.py','path_study.py','context_check.py']:
        put(HERE/name)
    for p in OUT.rglob('*'):
        if p.is_file()and p.suffix.lower() in ('.html','.md','.json','.csv'):put(p)
    for path,raw in files.items():
        if path.endswith('.py'):compile(raw,path,'exec')
        if path.endswith('.json'):json.loads(raw)
        if path.startswith('outputs/'):
            for secret in (b'c:\\\\users\\\\',b'c:/users/',b'bearer ',b'scope_ticket',b'openai_api_key',b'qwen_server_token',b'reasoning_content',b'<think>'):
                assert secret not in raw.lower(),(path,secret)
    files['hashes.json']=json.dumps({name:digest(raw)for name,raw in sorted(files.items())},indent=2).encode()
    output=HERE/'check.tmp'
    with zipfile.ZipFile(output,'w')as z:
        for name,raw in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(name,(2026,12,12,18,0,0)),raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with tempfile.TemporaryDirectory()as scratch,zipfile.ZipFile(output)as z:
        assert z.testzip() is None
        assert all((Path(scratch)/x).resolve().is_relative_to(Path(scratch).resolve()) for x in z.namelist())
        z.extractall(scratch)
        subprocess.run([sys.executable,'-B','-S','-X','utf8','work/qop5/audit.py'],cwd=scratch,timeout=30,check=True)
    dest=OUT/'research-kit.zip';output.replace(dest)
    print('Kit',len(files),'files',dest.stat().st_size,sha(dest))
if __name__=='__main__':kit()
