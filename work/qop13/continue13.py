"""Local-only coordinator. Stop if game or ordinary service becomes active."""
from paths13 import *
import subprocess
def run(name,*args):
    subprocess.run([sys.executable,'-B','-X','utf8',str(H/(name+'.py')),*args],cwd=ROOT,check=True)
if __name__=='__main__':
    assert len(list((H/'measured/long').glob('*/ready.json')))==6
    run('results13')
    run('more13')
    run('check13','long')
    for group in ['threshold','carry','fork']:
        assert not (H/'measured'/group).exists()
        print('Starting',group,now(),flush=True)
        run(group+'13','--live')
        run('check13',group)
    print('All sessions closed',now(),flush=True)
