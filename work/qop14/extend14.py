from paths14 import *
import subprocess
if __name__=='__main__':
    assert (OUT/'verification-results.json').exists()
    for s,d in [('follow14','follow'),('joint14','joint')]:
        assert not (H/'measure'/d).exists()
        subprocess.run([sys.executable,'-B','-X','utf8',str(H/(s+'.py')),'--live'],cwd=ROOT,check=True)
        print('Recorded',d,now(),flush=True)
