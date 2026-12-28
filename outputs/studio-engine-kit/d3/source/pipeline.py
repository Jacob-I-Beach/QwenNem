"""Resume only after a verified initial deployment and the frozen preregistration."""
from local import *
import psutil
def run311():
    return str(Path(os.environ['LOCALAPPDATA'])/'Programs/Python/Python311/python.exe')
def stage(args):
    exe=run311()if args[0]=='fit.py'else sys.executable
    log('begin',args)
    halt()
    stamp=ROOT/('job-'+args[0].split('.')[0]+'-'+(args[1]if len(args)>1 else 'fit'))
    with stamp.with_suffix('.log').open('wb')as f:
        result=subprocess.run([exe,'-X','utf8','-u','-B',*args],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        print(stamp.with_suffix('.log').read_text('utf8',errors='replace')[-1206:]);result.check_returncode()
    log('end',args)
def guard():
    proof=read(ROOT/'before-run.json')
    assert proof['removed']and proof['second']==id1['shards'][model_files[1]]
    for key in ['base','frozen']:assert len(list((ROOT/key/'results').glob('*.json')))==68
    check=read(ROOT/'d3-plan.json')
    for name,h in check['files'].items():require(ROOT/name,h)
    assert read(ROOT/'pin.json')['protocol']==check['protocol']
    assert Path(run311()).is_file()
    halt()
    assert shutil.disk_usage(ROOT).free>35*2**30
def launch(start=0):
    guard()
    for args in [['native.py','before'],['fit.py'],['export.py','run'],['native.py','after'],['campaign.py','after']][start:]:
        if (ROOT/'halt').exists():raise InterruptedError()
        if any((p.info['name']or'').lower()in ('rocketleague.exe','qwen studio.exe','rustingstrata.exe','ordered.exe','reader.exe')for p in psutil.process_iter(['name'])):raise RuntimeError('check other active clients')
        stage(args)
if __name__=='__main__':
    if sys.argv[1]=='freeze':
        files=['native.py','fit.py','export.py','course.py','course.json','cases.json','database.py','cases.py','puzzles.py','campaign.py','pipeline.py','parity.json']
        rec=dict(time=time.strftime('%Y-%m-%d %H:%M:%S'),protocol=read(ROOT/'pin.json')['protocol'],files={n:sha(ROOT/n)for n in files})
        assert Path(run311()).is_file()
        assert not (ROOT/'d3-plan.json').exists()
        write(ROOT/'d3-plan.json',rec)
        log('frozen')
    else:
        if sys.argv[1]=='wait':
            pid=int(sys.argv[2])
            try:
                proc=psutil.Process(pid)
                assert any(x.endswith('campaign.py')for x in proc.cmdline())
                proc.wait()
            except psutil.NoSuchProcess:pass
        launch(int(sys.argv[1]) if sys.argv[1].isdigit()else 0)
