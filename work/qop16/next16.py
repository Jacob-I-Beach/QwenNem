"""Keep stages distinct and replay the same interventions without retuning."""
from paths16 import *
import subprocess
def execute(script,*args):
    subprocess.run([sys.executable,'-B','-X','utf8',str(H/(script+'.py')),*args],cwd=ROOT,check=True)
if __name__=='__main__':
    assert all((H/'runs/generation'/mode/'done.json').is_file()for mode in ['stock','noop','learned','direction'])
    if not (OUT/'counter-results.json').is_file():execute('bindprobe16')
    execute('fixed16','--live')
