"""Automatic execution. Only project inputs are forwarded to the study daemon."""
from agent29 import *
from plan29 import design
def main_run(fourth=False):
    assert (OUT/'protocol.json').is_file()
    p=design();jobs=read(OUT/'projects.json')
    r.check();r.bind('r4')
    if fourth:
        assert read(OUT/'primary.json')['gate']['passes']
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as tmp:
        x=Path(tmp).resolve(strict=True)
        assert x.parent==Path(tempfile.gettempdir()).resolve(strict=True)and not x.is_symlink()
        setup(x)
        with r.st.reserve('factor'if fourth else 'main')as root:
            for j,block in enumerate(p['groups']):
                for arm in ('D' if fourth else block['arms']):
                    jobs_here=[k+arm for k in block['ids'] if not (F/(k+arm+'.json')).exists()]
                    if not jobs_here:continue
                    tag,plus=mapping(arm)
                    prefix=str(j)+arm
                    loc=root/prefix;v=0
                    while loc.exists():
                        v+=1;loc=root/(prefix+'_'+str(v))
                    file=H/'operations'/(loc.name+'.json')
                    assert not file.exists()
                    record=dict(group=j,arm=arm,tickets=jobs_here,version=tag,plus=plus,start=now())
                    save(file,record)
                    with r.use(loc,tag,split=plus)as z:
                        d.ACTIVE.clear();d.ACTIVE.update(z)
                        d.drv.e.batch(F,jobs,jobs_here,True,limit=18)
                        r.st.idle()
                    data=r.srv.inspect(loc)
                    counts=[json.loads(z[10:])for z in (loc/'stderr.log').read_text('utf8',errors='replace').splitlines()if z.startswith('R28COUNTS ')]
                    end=dict(ended=now(),channel=counts,server=data)
                    save(file,dict(record,**end))
                    print('Completed',loc.name,len(data['usage']),now(),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:main_run('--fourth'in sys.argv)
    else:print('Pass --live only for a new isolated run.')
