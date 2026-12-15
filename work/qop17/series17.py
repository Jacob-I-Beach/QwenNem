"""Run independently locked live stages in separate processes with ordinary Qwen restored between stages."""
from paths17 import *
import subprocess
def stage(script,*args):
    if (H/'pause').exists():raise RuntimeError('Paused')
    subprocess.run([sys.executable,'-B','-X','utf8',str(H/(script+'.py')),*args],cwd=ROOT,check=True)
if __name__=='__main__':
    assert (OUT/'format-activation.json').exists()
    if not (OUT/'fine-results.json').exists():stage('detail17')
    stage('stability17','--live')
    stage('compare17')
