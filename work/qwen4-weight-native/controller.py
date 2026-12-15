"""Local client of the dedicated native Desktop daemon that launched this process."""
import importlib
import json
import os
from pathlib import Path
import time
import traceback
from urllib.parse import urlsplit
import requests
from common import HERE, LAB, LIVE, RUNTIME, get, put
from gateway import start_gateway

class Desktop:
    def __init__(self):
        self.parent=int(os.environ["QWEN_FOURWAY_DAEMON_PID"])
        if os.environ.get("QWEN_CODE_DESKTOP")!="1" or str(LIVE.resolve())!=str(Path(os.environ["QWEN_DESKTOP_WORKSPACE"]).resolve()):
            raise RuntimeError("Expected the experiment's native Desktop process")
        self.http=requests.Session()
        self.http.trust_env=False
        self.http.headers.update({"Authorization":"Bearer "+os.environ.pop("QWEN_SERVER_TOKEN")})
        self.base=None
        for _ in range(450):
            for p in (RUNTIME/"daemon").glob("daemon-*.json"):
                try:d=get(p)
                except (OSError,ValueError):continue
                if d.get("pid")!=self.parent:continue
                self.base="http://127.0.0.1:"+str(int(d["port"]))
                try:
                    info=self.request("GET","/health?deep=true",timeout=3)
                    if info.get("status")=="ok":return
                except Exception:pass
            time.sleep(.4)
        raise RuntimeError("Own native daemon did not publish a healthy authenticated listener")
    def request(self, method,path, data=None,timeout=35):
        if not path.startswith("/") or urlsplit(path).netloc or path.startswith("//"):
            raise ValueError("Expected a Desktop API route")
        resp=self.http.request(method,self.base+path,json=data,timeout=timeout)
        if not resp.ok:
            raise RuntimeError(f"{method} {path} HTTP {resp.status_code}: "+resp.text[:520])
        return resp.json() if resp.content else {}

def main():
    gateway=start_gateway()
    desktop=Desktop()
    caps=desktop.request("GET","/capabilities")
    available=caps.get("features",{})
    put(LAB/"ready.json",{"pid":os.getpid(),"desktop_daemon_pid":desktop.parent,"native_instance":True,
                          "daemon_url":desktop.base,"workspace":str(LIVE),"features":available,"at":time.time()})
    print("Authenticated native app worker ready",desktop.parent,flush=True)
    while True:
        for command in sorted((LAB/"commands").glob("*.json")):
            finished=LAB/"answers"/command.name
            if finished.exists():continue
            instruction=get(command)
            try:
                import worker
                worker=importlib.reload(worker)
                if instruction["op"]=="stop":
                    put(finished,{"ok":True});gateway.shutdown();return
                result=worker.handle(desktop,instruction)
                put(finished,{"ok":True,"result":result,"ended":time.time()})
            except Exception as exc:
                put(finished,{"ok":False,"error":str(exc),"trace":traceback.format_exc()[-2100:],"ended":time.time()})
                print("Command failed",command.name,type(exc).__name__,str(exc)[:240],flush=True)
        time.sleep(.25)

if __name__=="__main__":
    main()
