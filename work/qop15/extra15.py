"""Keep the recovery groups separate from the locked discovery and breadth results."""
from paths15 import *
import subprocess
if __name__=='__main__':
    assert (OUT/'breadth-results.json').is_file()
    for name,group in [('repair15','repair'),('interaction15','interaction')]:
        assert not (H/'sessions'/group).exists()
        subprocess.run([sys.executable,'-B','-X','utf8',str(H/(name+'.py')),'--live'],cwd=ROOT,check=True)
        print(group,'closed',now(),flush=True)
