"""The local Desktop lifetime monitor and private iPhone browser entry point.

Only the secondary Qwen Remote Access credential is handed to a phone.
The primary Desktop bearer and model API are never served by this program.
"""
from collections import OrderedDict
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import hashlib
import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import sys
import threading
import time
from urllib.parse import parse_qs, urlsplit
from urllib.request import build_opener, ProxyHandler

APP=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(APP/"runtime/host-libs"))
import psutil

DATA=Path(os.environ["LOCALAPPDATA"])/"LocalQwenDesktop/host"
CONFIG=DATA/"phone.json"
ENTRANCE=DATA/"remote.dpapi"
STATUS=DATA/"host.json"
LOCAL_INTENT=DATA/"local-open"
GUI=(Path(os.environ["LOCALAPPDATA"])/"Qwen Code Desktop/qwen-code-desktop.exe").resolve()
MODEL=(APP/"runtime/rustingstrata.exe").resolve()
RUNTIMES=APP.parents[1]/"work/qwen4-media/desktop-runtimes"
TS=Path(os.environ["ProgramFiles"])/"Tailscale/tailscale.exe"
PS=Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
QUIET=subprocess.CREATE_NO_WINDOW
MUTEX=r"Local\QwenLocalDesktopLifecycle-v1"
TAILNET=ipaddress.ip_network("100.64.0.0/10")
HTTP=build_opener(ProxyHandler({}))
kernel=ctypes.WinDLL("kernel32",use_last_error=True)
kernel.CreateMutexW.argtypes=(ctypes.c_void_p,wintypes.BOOL,wintypes.LPCWSTR)
kernel.CreateMutexW.restype=wintypes.HANDLE
kernel.WaitForSingleObject.argtypes=(wintypes.HANDLE,wintypes.DWORD)
kernel.WaitForSingleObject.restype=wintypes.DWORD
kernel.ReleaseMutex.argtypes=(wintypes.HANDLE,)
kernel.CloseHandle.argtypes=(wintypes.HANDLE,)
kernel.LocalFree.argtypes=(ctypes.c_void_p,)


def write(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+"."+str(os.getpid())+"."+secrets.token_hex(4)+".tmp")
    try:
        tmp.write_bytes(data);os.replace(tmp,path)
    finally:tmp.unlink(missing_ok=True)


def load(path, fallback=None):
    try:return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError,ValueError):return fallback


@contextmanager
def mutex(name, timeout):
    handle=kernel.CreateMutexW(None,False,name)
    if not handle:raise ctypes.WinError(ctypes.get_last_error())
    got=kernel.WaitForSingleObject(handle,timeout) in (0,0x80)
    try:yield got
    finally:
        if got:kernel.ReleaseMutex(handle)
        kernel.CloseHandle(handle)


class Blob(ctypes.Structure):
    _fields_=[("size",wintypes.DWORD),("data",ctypes.c_void_p)]


def protect(data, decrypt=False):
    buf=ctypes.create_string_buffer(data);inp=Blob(len(data),ctypes.addressof(buf));out=Blob()
    dll=ctypes.WinDLL("crypt32",use_last_error=True)
    function=dll.CryptUnprotectData if decrypt else dll.CryptProtectData
    if not function(ctypes.byref(inp),None,None,None,None,1,ctypes.byref(out)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:return ctypes.string_at(out.data,out.size)
    finally:kernel.LocalFree(out.data)


def tailscale(*args):
    result=subprocess.run([str(TS),*args],capture_output=True,timeout=6,creationflags=QUIET)
    if result.returncode:raise OSError("Tailscale is unavailable.")
    return json.loads(result.stdout)


def configure(device=None):
    status=tailscale("status","--json");me=status.get("Self") or {}
    address=next((v for v in me.get("TailscaleIPs",[]) if ipaddress.ip_address(v) in TAILNET),None)
    if status.get("BackendState")!="Running" or not address or not me.get("ID") or not me.get("UserID"):
        raise RuntimeError("Connect this Windows PC to its Tailscale account first.")
    peers=[v for v in (status.get("Peer") or {}).values() if v.get("UserID")==me["UserID"] and v.get("OS")=="iOS"]
    selected=device or (load(CONFIG,{}) or {}).get("phone")
    matches=[v for v in peers if selected in (v.get("ID"),v.get("HostName"))] if selected else peers
    if len(matches)!=1:
        raise ValueError("Select exactly one of your Tailscale iOS devices with configure DEVICE-NAME.")
    data={"enabled":True,"address":address,"owner":str(me["UserID"]),"self":me["ID"],"phone":matches[0]["ID"],
          "entry_port":48187,"shell_port":48188}
    write(CONFIG,json.dumps(data).encode())
    print("Private browser entry: http://"+address+":"+str(data["entry_port"])+"/")


def publish():
    cfg=load(CONFIG,{})
    if not cfg.get("enabled"):raise ValueError("Phone access is disabled.")
    obj=json.loads(sys.stdin.buffer.read(4097))
    parent=psutil.Process(os.getppid())
    if not (parent.name().casefold()=="node.exe" and Path(parent.exe()).resolve().is_relative_to(RUNTIMES.resolve())):
        raise ValueError("Unexpected publisher.")
    if not any(Path(p.exe()).resolve()==GUI for p in parent.parents() if p.pid>4):
        raise ValueError("An active native Desktop must own the listener.")
    url=urlsplit(obj["url"])
    if (url.scheme!="http" or url.hostname!=cfg["address"] or url.port!=cfg["shell_port"] or
        url.username or url.password or url.query or url.fragment or url.path not in ("","/") or
        not re.fullmatch(r"[A-Za-z0-9_-]{43}",obj["token"])):
        raise ValueError("Unexpected mobile endpoint.")
    data={"url":url.geturl().rstrip("/"),"token":obj["token"],"pid":parent.pid,"birth":parent.create_time()}
    write(ENTRANCE,protect(json.dumps(data).encode()))


def current_entrance(cfg):
    try:
        data=json.loads(protect(ENTRANCE.read_bytes(),True))
        p=psutil.Process(data["pid"])
        if abs(p.create_time()-data["birth"])>.001 or not Path(p.exe()).resolve().is_relative_to(RUNTIMES.resolve()):return None
        if data["url"]!=f"http://{cfg['address']}:{cfg['shell_port']}":return None
        return data
    except (psutil.Error,OSError,ValueError,KeyError):return None


def desktop():
    for p in psutil.process_iter(["name"]):
        try:
            if (p.info["name"] or "").casefold()=="qwen-code-desktop.exe" and Path(p.exe()).resolve()==GUI:return p
        except (psutil.Error,OSError):pass
    return None


def model():
    try:
        mark=load(APP/"state/server-process.json",{})
        p=psutil.Process(mark["id"])
        # .NET UTC ticks since year 1; Windows process start times are seconds
        # since 1970. Keep the executable check as well as the birth time.
        if Path(p.exe()).resolve()==MODEL and abs(p.create_time()-(int(mark["ticks"])-621355968000000000)/1e7)<.002:return p
    except (psutil.Error,OSError,ValueError,KeyError):pass
    return None


def alive(p):
    try:return p is not None and p.is_running()
    except psutil.Error:return False


def is_local_desktop(p):
    try:
        e=p.environ()
        return e.get("QWEN_LOCAL_DESKTOP")=="1" and Path(e.get("QWEN_DESKTOP_RUNTIME_DIR","")).resolve().is_relative_to(RUNTIMES.resolve())
    except (psutil.Error,OSError):return False


def local_use_since(gui, when):
    # If the user takes over the phone-launched window locally, it becomes
    # a normal Desktop session. Only process identity and input age are read.
    class LastInput(ctypes.Structure):
        _fields_=[("size",wintypes.UINT),("ticks",wintypes.DWORD)]
    user=ctypes.windll.user32
    user.GetForegroundWindow.restype=wintypes.HWND
    hwnd=user.GetForegroundWindow()
    if not hwnd:return False
    pid=wintypes.DWORD()
    user.GetWindowThreadProcessId.argtypes=(wintypes.HWND,ctypes.POINTER(wintypes.DWORD))
    user.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
    if pid.value!=gui.pid:return False
    event=LastInput(ctypes.sizeof(LastInput),0)
    if not user.GetLastInputInfo(ctypes.byref(event)):return False
    kernel.GetTickCount.restype=wintypes.DWORD
    idle=((kernel.GetTickCount()-event.ticks)&0xffffffff)/1000
    return time.time()-idle>when+1


class Host:
    def __init__(self):
        self.gui=None;self.backend=None;self.children={};self.missing=0;self.phone_owned=False
        self.remote_until=0.;self.last_mobile=0.;self.woke_at=0.;self.lock=threading.Lock();self.last_state=None
        previous=load(STATUS,{}) or {}
        self.last_close=previous.get("last_close")
        old=desktop()
        if old and previous.get("desktop_pid")==old.pid and previous.get("desktop_birth")==old.create_time():
            self.phone_owned=bool(previous.get("phone_started"));self.woke_at=previous.get("woke_at") or time.time()
            self.last_mobile=time.time()

    def request_start(self, cfg):
        with self.lock:
            if desktop() is not None or time.monotonic()<self.remote_until:return
            self.remote_until=time.monotonic()+150;self.last_mobile=self.woke_at=time.time();self.phone_owned=True
            subprocess.Popen([str(PS),"-NoLogo","-NoProfile","-NonInteractive","-WindowStyle","Hidden",
                              "-ExecutionPolicy","Bypass","-File",str(APP/"Start Local Qwen Desktop.ps1"),"-FromPhone"],
                             stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=QUIET)

    def request_close(self):
        with self.lock:
            gui=self.gui
            if not self.phone_owned or not alive(gui):return False
            # Close only the window this phone launch owns; do not force it.
            import ctypes.wintypes as wt
            cb=ctypes.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
            user=ctypes.windll.user32
            @cb
            def close(hwnd,unused):
                pid=wt.DWORD();user.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
                if pid.value==gui.pid and user.IsWindowVisible(hwnd):user.PostMessageW(hwnd,0x0010,0,0)
                return True
            user.GetWindowThreadProcessId.argtypes=(wt.HWND,ctypes.POINTER(wt.DWORD))
            user.IsWindowVisible.argtypes=(wt.HWND,)
            user.PostMessageW.argtypes=(wt.HWND,wt.UINT,wt.WPARAM,wt.LPARAM)
            user.EnumWindows.argtypes=(cb,wt.LPARAM)
            user.EnumWindows(close,0);return True

    def tick(self):
        now=time.time()
        p=self.gui if alive(self.gui) else desktop()
        if p is not None and (p==self.gui or is_local_desktop(p)):
            self.gui=p;self.missing=0;self.remote_until=0
            gpu=model()
            if gpu:self.backend=gpu
            try:
                current=p.children(recursive=True)
                self.children={q.pid:q for q in current}|{i:q for i,q in self.children.items() if alive(q)}
            except psutil.Error:pass
            if self.phone_owned and local_use_since(p,self.woke_at):self.phone_owned=False
            if self.phone_owned:
                try:
                    if LOCAL_INTENT.stat().st_mtime >= self.woke_at:self.phone_owned=False
                except OSError:pass
            if self.phone_owned:
                cfg=load(CONFIG,{})
                info=current_entrance(cfg) if cfg.get("enabled") else None
                if info:
                    try:
                        conns=psutil.Process(info["pid"]).net_connections(kind="tcp")
                        if any(c.laddr and c.raddr and c.laddr.port==cfg["shell_port"] and c.raddr.ip!=cfg["address"]
                               and c.status in ("ESTABLISHED","NONE") for c in conns):self.last_mobile=now
                        if now-self.last_mobile>300 and not self.busy():
                            self.request_close();self.last_mobile=now
                    except psutil.Error:pass
        elif self.gui is not None:
            self.missing+=1
            if self.missing>=2:
                with mutex(MUTEX,150) as got:
                    if not got or desktop() is not None:return
                    # Recheck identity immediately before touching each process.
                    gone=list(self.children.values());gpu=self.backend
                    if alive(gpu) and gpu==model():gone.append(gpu)
                    for process in gone:
                        try:
                            if alive(process):process.terminate()
                        except psutil.Error:pass
                    self.last_close={"at":now,"window_pid":self.gui.pid,"backend_pid":gpu.pid if gpu else None}
                    self.gui=None;self.backend=None;self.children={};self.missing=0;self.phone_owned=False
        gui_live=alive(self.gui)
        state={"host_pid":os.getpid(),"desktop_pid":self.gui.pid if gui_live else None,
               "desktop_birth":self.gui.create_time() if gui_live else None,"woke_at":self.woke_at,
               "backend_pid":self.backend.pid if alive(self.backend) else None,"phone_started":self.phone_owned,"last_close":self.last_close}
        if state!=self.last_state:
            write(STATUS,json.dumps(state).encode());self.last_state=state

    @staticmethod
    def busy():
        try:
            with HTTP.open("http://127.0.0.1:8097/api/stats",timeout=2) as r:return bool(json.load(r).get("busy",1))
        except (OSError,ValueError):return True


def page(body, refresh=False):
    return ("<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            + ("<meta http-equiv=refresh content='2;url=/opening'>" if refresh else "") +
            "<title>Local Qwen</title><style>:root{color-scheme:light dark;font:17px/1.5 system-ui}main{max-width:30rem;"
            "margin:12vh auto;padding:1.4rem}h1{font-size:1.8rem}button{font:inherit;padding:.65rem 1rem;border-radius:.55rem;"
            "border:1px solid GrayText;cursor:pointer}form{margin:1rem 0}</style><main><h1>Local Qwen</h1>"+body+"</main></html>").encode()


class Entry(BaseHTTPRequestHandler):
    timeout=12
    def log_message(self,*args):pass
    def allowed(self):
        cfg=self.server.cfg;ip=self.client_address[0]
        if self.headers.get("Host","").lower()!=f"{cfg['address']}:{cfg['entry_port']}":return None
        try:
            if ipaddress.ip_address(ip) not in TAILNET:return None
            with self.server.lock:
                cached=self.server.identities.get(ip)
                if cached and cached[0]>time.monotonic():return cached[1]
            record=tailscale("whois","--json",ip);node=record.get("Node") or {}
            if str(node.get("User"))!=cfg["owner"] or str((record.get("UserProfile") or {}).get("ID"))!=cfg["owner"]:return None
            sid=node.get("StableID")
            if not sid or (sid!=cfg["self"] and (sid!=cfg.get("phone") or str((node.get("Hostinfo") or {}).get("OS","")).casefold()!="ios")):return None
            with self.server.lock:self.server.identities[ip]=(time.monotonic()+20,sid)
            return sid
        except (OSError,ValueError,subprocess.SubprocessError):return None
    def send(self,code,body=b"",location=None):
        self.send_response(code);self.send_header("Cache-Control","no-store");self.send_header("Referrer-Policy","same-origin")
        self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; form-action 'self' http://"+self.server.cfg["address"]+":"+str(self.server.cfg['shell_port'])+"; base-uri 'none'; frame-ancestors 'none'")
        self.send_header("X-Content-Type-Options","nosniff")
        if location:self.send_header("Location",location)
        self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(body)));self.end_headers()
        if body:self.wfile.write(body)
    def form(self,sid,action,label):
        nonce=secrets.token_urlsafe(24)
        with self.server.lock:
            now=time.monotonic()
            for k,v in list(self.server.nonces.items()):
                if v[2]<now:self.server.nonces.pop(k,None)
            if len(self.server.nonces)>256:self.server.nonces.popitem(last=False)
            self.server.nonces[nonce]=(sid,action,now+300)
        return f"<form method=post action='/{action}'><input type=hidden name=nonce value='{nonce}'><button>{html.escape(label)}</button></form>"
    def do_GET(self):
        sid=self.allowed()
        if not sid:return self.send(403,page("<p>Connect this iPhone to the PC’s Tailscale account and reopen the private bookmark.</p>"))
        if self.path=="/opening":
            with self.server.lock:until=self.server.opening.get(sid,0)
            if time.monotonic()>until:return self.send(200,page("<p>The startup request expired.</p><a href='/'>Return to Qwen</a>"))
            info=current_entrance(self.server.cfg)
            if not info:return self.send(200,page("<p>Starting Qwen on your PC… This page will open the chat when it’s ready.</p>",True))
            with self.server.lock:
                self.server.opening.pop(sid,None)
            with self.server.host.lock:self.server.host.last_mobile=time.time()
            return self.send(303,location=info["url"]+"/#token="+info["token"])
        if self.path!="/":return self.send(404)
        cfg=self.server.cfg;ready=bool(current_entrance(cfg));host=self.server.host
        text="<p>"+("Qwen is open on your PC." if ready else "Open Qwen on your PC from this browser.")+"</p>"
        text+=self.form(sid,"open","Open Qwen")
        if ready and host.phone_owned:text+=self.form(sid,"stop","Close the phone-started Qwen session")
        self.send(200,page(text))
    def do_POST(self):
        sid=self.allowed();cfg=self.server.cfg
        if not sid:return self.send(403)
        action=self.path.removeprefix("/")
        if action not in ("open","stop"):return self.send(404)
        if self.headers.get("Origin") not in (None,"http://"+self.headers["Host"]):return self.send(403,page("<p>Reload the private bookmark in Safari and tap Open Qwen again.</p>"))
        try:n=int(self.headers.get("Content-Length","0"))
        except ValueError:return self.send(400)
        if not 0<n<512 or self.headers.get_content_type()!="application/x-www-form-urlencoded":return self.send(400)
        code=parse_qs(self.rfile.read(n).decode("ascii","replace")).get("nonce",[""])[0]
        with self.server.lock:grant=self.server.nonces.pop(code,None)
        if not grant or grant[:2]!=(sid,action) or grant[2]<time.monotonic():return self.send(403,page("<p>Reopen your bookmark to start a fresh request.</p>"))
        host=self.server.host
        if action=="stop":
            return self.send(200,page("<p>Closing Qwen.</p>" if host.request_close() else "<p>The PC owns the current Qwen session.</p>"))
        if not current_entrance(cfg):host.request_start(cfg)
        with self.server.lock:self.server.opening[sid]=time.monotonic()+145
        self.send(303,location="/opening")


class Server(ThreadingHTTPServer):
    daemon_threads=True
    # Windows must not let another listener share this port.
    allow_reuse_address=False
    def server_bind(self):
        self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()


def run():
    with mutex(r"Local\QwenPrivatePhoneHost-v1",0) as got:
        if not got:return
        host=Host();server=None;next_try=0;previous_power=None
        try:
            while True:
                try:host.tick()
                except (OSError,ValueError,psutil.Error):pass
                cfg=load(CONFIG,{})
                enabled=bool(cfg.get("enabled"))
                if enabled!=previous_power:
                    # Keep this always-on desktop awake; allow the display to turn off.
                    kernel.SetThreadExecutionState(0x80000001 if enabled else 0x80000000);previous_power=enabled
                if server and (not enabled or server.cfg!=cfg):
                    server.shutdown();server.server_close();server=None
                if enabled and not server and time.monotonic()>=next_try:
                    next_try=time.monotonic()+5
                    try:
                        if ipaddress.ip_address(cfg["address"]) not in TAILNET:raise ValueError()
                        server=Server((cfg["address"],cfg["entry_port"]),Entry)
                        server.cfg=cfg;server.host=host;server.lock=threading.Lock()
                        server.nonces=OrderedDict();server.identities={};server.opening={}
                        threading.Thread(target=server.serve_forever,daemon=True).start()
                    except (OSError,ValueError):server=None
                time.sleep(1)
        finally:
            if server:server.shutdown();server.server_close()
            kernel.SetThreadExecutionState(0x80000000)


if __name__=="__main__":
    op=sys.argv[1] if len(sys.argv)>1 else ""
    if op=="run":run()
    elif op=="configure":configure(sys.argv[2] if len(sys.argv)>2 else None)
    elif op=="disable-phone":
        cfg=load(CONFIG,{})
        if cfg:
            cfg["enabled"]=False;write(CONFIG,json.dumps(cfg).encode())
        ENTRANCE.unlink(missing_ok=True)
        print("Phone access disabled. Desktop lifecycle management remains available.")
    elif op=="publish":publish()
    elif op=="claim-local":write(LOCAL_INTENT,b"desktop\n")
    else:raise SystemExit("Expected run, configure, publish, or claim-local.")
