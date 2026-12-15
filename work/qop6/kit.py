from base import *
import tempfile,subprocess,zipfile,sys
def build():
    files={}
    def add(p,name=None):
        assert p.is_file() and p.resolve().is_relative_to(ROOT.resolve()) and p.stat().st_size<4_000_000
        files[name or p.relative_to(ROOT).as_posix()]=p.read_bytes()
    add(HERE/'README.md','README.md')
    add(ROOT/'outputs/Qwen4-routing-observer/LICENSE.md','LICENSE.md')
    for rel in read(OUT/'protocol.json')['source']:add(ROOT/rel)
    for name in ['display.py','ui.py','board.html','audit.py','scores.py','held.py','focus_lab.py','focus.py','fresh_scores.py','lessons.py','effect_proof.py','reconcile.py','interpret.py','prompt_audit.py','costs.py']:
        add(HERE/name)
    for f in OUT.iterdir():
        if f.is_file() and f.suffix.lower() in ('.csv','.json','.html','.md') and f.name not in ('profile-manifest.json','Try the profile.md'):add(f)
    for k,v in files.items():
        if k.endswith('.py'):compile(v,k,'exec')
        if k.endswith('.json'):json.loads(v)
        if k.startswith('outputs/'):
            for sensitive in (b'c:\\\\users\\\\',b'c:/users/',b'bearer ',b'scope_ticket',b'qwen_server_token',b'openai_api_key',b'reasoning_content',b'<think>'):
                assert sensitive not in v.lower(),(sensitive,k)
    files['SHA256.json']=(json.dumps({k:digest(v) for k,v in sorted(files.items())},indent=2)+'\n').encode()
    temp=HERE/'replay.tmp'
    with zipfile.ZipFile(temp,'w')as z:
        for name,v in sorted(files.items()):z.writestr(zipfile.ZipInfo(name,(2026,12,12,20,0,0)),v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with tempfile.TemporaryDirectory()as tmp,zipfile.ZipFile(temp)as z:
        assert not z.testzip() and len(z.namelist())==len(files)
        assert all((Path(tmp)/name).resolve().is_relative_to(Path(tmp).resolve()) for name in z.namelist())
        z.extractall(tmp)
        subprocess.run([sys.executable,'-B','-S','-X','utf8','work/qop6/audit.py'],cwd=tmp,check=True,timeout=40)
    path=OUT/'research-kit.zip';temp.replace(path)
    print('Kit',len(files),'entries',path.stat().st_size,sha(path))
if __name__=='__main__':build()
