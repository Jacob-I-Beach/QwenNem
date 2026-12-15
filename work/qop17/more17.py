from paths17 import *
import subprocess
if __name__=='__main__':
    assert (OUT/'stability-results.json').exists()
    for task,artifact in [('warm17','warm-results'),('propagate17','propagation'),('labels17','label-results')]:
        if (H/'pause').exists():raise RuntimeError('Pause')
        if not (OUT/(artifact+'.json')).exists():subprocess.run([sys.executable,'-B','-X','utf8',str(H/(task+'.py')),'--live'],cwd=ROOT,check=True)
        print('Checked stage',task,now(),flush=True)
