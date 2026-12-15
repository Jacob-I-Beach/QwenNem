"""Retain all submitted attempts and release the isolated temporary directories after each session."""
from base11 import *
import driver11 as core,jobs11,score11,analyze11 as a,tempfile,contextlib,types,shutil
def space_limited(place):
    lab=core.lab
    old=lab.tempfile.TemporaryDirectory
    @contextlib.contextmanager
    def step(**opts):
        seen=set(place.iterdir())
        with old(**opts)as name:yield name
        # driver10 retired this run's own empty-at-start fixture. The only retained study data is in H/runs.
        new=[p for p in place.iterdir()if p not in seen and re.fullmatch(r'used-[0-9a-f]{32}',p.name)]
        if len(new)!=1:raise ValueError('Unrecognized study folder')
        p,=new
        if p.parent!=place or p.resolve()!=p or p.resolve().parent!=place.resolve()or p.is_symlink()or os.path.isjunction(p):raise ValueError('Unexpected study root')
        if not (p/'active.txt').exists()or not (p/'profile/settings.json').is_file():raise ValueError('Unexpected fixture')
        total=sum(f.stat().st_size for f in p.rglob('*')if f.is_file())
        shutil.rmtree(p)
        print('Released one disposable profile',round(total/2**20,2),'MiB, free',shutil.disk_usage(place).free//2**20,flush=True)
    lab.tempfile=types.SimpleNamespace(TemporaryDirectory=step)
def main():
    assert score11.lock()
    seq=jobs11.ORDER
    x=a.data()
    first=[k for k in seq if k in x]
    assert first==seq[:len(first)]and first[:13]==seq[:13]
    for tag in first:a.check_tag(tag,x[tag],jobs11.build()[tag[:2]])
    frozen(OUT/'resume.json',dict(before=seq[:13],verified_engine_rows=76,initial_hash={k:digest(enc(x[k]))for k in seq[:13]},script=sha(H/'resume11.py'),
       reason='Disk guard stopped before the next submission. All 76 calls matched the 13 saved attempts. The OS released temporary space on exit. Continue with the remaining jobs and release individual temporary profiles after capture. The study path changed between 05E and 05C. Keep the original as primary and add a separate matched-path repeat of 05E immediately after 05C.'))
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as d:
        place=Path(d).resolve()
        core.setup(place);space_limited(place);core.n.demo=core.demo
        if '05C'not in first:
            core.e.batch(H/'runs',jobs11.bank(),['05C'],True)
            if (H/'runs/05C.json').is_file():core.e.batch(H/'repeat',jobs11.bank(),['05E'],True)
        core.e.batch(H/'runs',jobs11.bank(),seq,True)
    print('Resumed batch finished',core.n.idle(),now(),flush=True)
if __name__=='__main__':main()
