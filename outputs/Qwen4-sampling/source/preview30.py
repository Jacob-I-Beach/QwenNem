"""Prepare an opt-in runtime copy for the already installed Windows client. No modification to an existing profile."""
from common30 import *
PROVIDER=Path('lib/chunks/chunk-NRDYMRAY.js')
STOCK=d.n.RUNTIME
def prepared():
    assert STOCK.is_dir() and STOCK.parent.name=='desktop-runtimes'
    m=STOCK/PROVIDER
    source=m.read_bytes()
    old=b'this.flattenGptReasoningEffort(result);return this.flattenDeepSeekReasoningEffort(result)'
    new=b'this.flattenGptReasoningEffort(result);return sampleForeground30(this.flattenDeepSeekReasoningEffort(result),this.contentGeneratorConfig,process.env.QWEN_LOCAL_DESKTOP==="1")'
    assert source.count(old)==1
    hook=(H/'preset30.js').read_bytes()
    assert b'sampleForeground30'not in source
    file=source.replace(old,new)+b'\n'+hook
    target=STOCK.parent/('sampler-'+digest(file)[:17])
    assert target.parent.resolve()==STOCK.resolve().parent and not target.is_symlink()and not target.is_junction()
    if not target.exists():
        # Deliberately use independent files. A hardlinked edit would reach the daily runtime.
        assert not any(p.is_symlink()or p.is_junction()for p in STOCK.rglob('*'))
        temp=Path(tempfile.mkdtemp(prefix='preparing-sampling-',dir=STOCK.parent)).resolve(strict=True)
        assert temp.parent==STOCK.parent.resolve()and temp.name.startswith('preparing-sampling-')
        shutil.copytree(STOCK,temp,dirs_exist_ok=True,ignore=lambda loc,names:[PROVIDER.name] if Path(loc)==m.parent else [])
        p=temp/PROVIDER;assert not p.exists()
        p.write_bytes(file)
        assert sha(m)==digest(source)and sha(p)==digest(file)
        subprocess.run([str(temp/'node/node.exe'),'--check',str(p)],check=True,timeout=18,creationflags=subprocess.CREATE_NO_WINDOW)
        assert not target.exists()and target.parent.resolve()==temp.parent
        for attempt in range(24):
            try:temp.rename(target);break
            except PermissionError:
                if attempt==23:raise
                time.sleep(.4)
    assert sha(m)==digest(source)and sha(target/PROVIDER)==digest(file)and not (target/PROVIDER).samefile(m)
    assert sha(STOCK/'manifest.json')==sha(target/'manifest.json')
    info=dict(stock=sha(m),new=sha(target/PROVIDER),hook=digest(hook),launcher=sha(APP/'Start Local Qwen Desktop.ps1'),manifest=sha(STOCK/'manifest.json'))
    save(H/'preview-info.json',dict(info,path=str(target)))
    return target
if __name__=='__main__':print(prepared())
