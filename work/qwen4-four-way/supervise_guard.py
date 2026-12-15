"""Restart only the identical game observer after a helper exit; never fill missing samples."""
from pathlib import Path
import os
import subprocess
import sys
import time
from common import HERE,LAB,put

def main():
    flag=LAB/"finish-game-guard"
    target=HERE/"game_guard.py"
    with (LAB/"observer-diagnostics.log").open("ab",buffering=0) as log:
        while not flag.exists():
            child=subprocess.Popen([sys.executable,"-u",str(target)],cwd=HERE,
                                   stdin=subprocess.DEVNULL,stdout=log,stderr=log,
                                   creationflags=subprocess.CREATE_NO_WINDOW)
            put(LAB/"observer-supervisor.json",{"pid":os.getpid(),"child":child.pid,"started":time.time()})
            rc=child.wait()
            log.write(f"Observer {child.pid} exited {rc} at {time.time()}.\n".encode())
            if not flag.exists():time.sleep(.15)

if __name__=="__main__":main()
