import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from study import HERE

def job(name,args):
    with (HERE/(name+".out")).open("wb") as out,(HERE/(name+".err")).open("wb") as err:
        p=subprocess.run([sys.executable,"-u",*map(str,args)],stdout=out,stderr=err,cwd=HERE,creationflags=subprocess.CREATE_NO_WINDOW)
    if p.returncode:raise RuntimeError(f"{name} failed. See its local error log.")

job("collect-panel",[HERE/"collect_group.py","panel"])
with ThreadPoolExecutor(max_workers=2) as pool:
    training=pool.submit(job,"fit",[HERE/"fit.py","core","panel"])
    image=pool.submit(job,"wai",[HERE.parent/"qwen4-image-lab/trial.py","wai"])
    training.result();image.result()
print("Weight fitting and WAI image check complete.")
