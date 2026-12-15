"""Separate hardware work session. Always close study workers and reload the original local service."""
from base12 import *
import bench12 as b
import timeline12
import shutil,traceback
def run(key,plans):
    print('Protocol',b.lock(),flush=True)
    assert re.fullmatch('[a-z0-9-]+',key)and len(list((H/'runs').glob('*.json')))==len(read(OUT/'order.json'))
    assert b.EXE.is_file()and sha(b.EXE)==read(OUT/'protocol.json')['engine']
    config=dict(group=key,plans=plans,script=sha(H/'campaign12.py'),started=now())
    freeze(OUT/('sequence-'+key+'.json'),config)
    with b.reserve(key)as stage:
        trace_ok=True
        for mode in plans:
            if mode=='tracefloat'and not trace_ok:continue
            try:
                b.launch(stage,mode)
                if b.PLANS[mode].get('trace'):timeline12.run(stage/mode)
            except Exception as exc:
                text=repr(exc)[:390];print('Stopped variant',mode,text,flush=True)
                save(stage/(mode+'-error.json'),dict(name=mode,error=type(exc).__name__,at=now(),frames=[dict(file=Path(z.filename).name,lineno=z.lineno)for z in traceback.extract_tb(exc.__traceback__)]))
                if mode=='trace':
                    trace_ok=False
                    if not (OUT/'input-control.json').exists()and not (stage/mode/'profile-status.txt').exists():continue
                if mode in ('trace','tracefloat','stages','floating')and 'control'not in text.lower():
                    b.idle()
                    continue
                raise
            print('Available MB',shutil.disk_usage(H).free//2**20,flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
