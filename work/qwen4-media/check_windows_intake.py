"""Exercise the patched app in an isolated Windows WebView2. Synthetic clips only."""
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from PIL import Image
from playwright.sync_api import sync_playwright

from check_native_worker import WORK, APP, generated_clip
sys.path.insert(0, str(APP / "tools"))
from desktop_runtime import linked_copy, prepare_runtime

STUDENT = "--student" in sys.argv
CONNECTION = "--connection" in sys.argv
ALIAS = "qwen4-student-r1" if STUDENT else "qwen4-local"


def port():
    with socket.socket() as s:
        s.bind(("127.0.0.1",0))
        return s.getsockname()[1]


class Recorder(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self, payload, mime="application/json"):
        self.send_response(200);self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(payload)));self.end_headers()
        try:self.wfile.write(payload)
        except (BrokenPipeError,ConnectionError):pass
    def do_GET(self):
        self.send(json.dumps({"object":"list","data":[{"id":ALIAS,"object":"model"}]}).encode())
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        mode="other";begin=-1;texts=[];photos=[]
        for i,m in enumerate(req.get("messages",[])):
            parts=m.get("content","");parts=[{"type":"text","text":parts}] if isinstance(parts,str) else parts or []
            for part in parts:
                if part.get("type")=="text":
                    t=part.get("text","");texts.append(t)
                    if m.get("role")=="user":
                        for letter in ["MEDIA-A","MEDIA-B","MEDIA-FOLLOW","SCOPE-READ","SCOPE-WRITE"]:
                            if letter in t: mode=letter;begin=i
                elif part.get("type")=="image_url":
                    url=part["image_url"]["url"];assert url.startswith("data:image/jpeg;base64,")
                    with Image.open(io.BytesIO(base64.b64decode(url.partition(",")[2],validate=True))) as im:
                        pic=im.convert("RGB");w,h=pic.size
                        # The two generated fixtures have known 16:9 or 9:16 shapes.
                        cols=3 if w<900 and h>800 else 2
                        rows=6//cols;th=(h-40)//rows;tw=w//cols
                        channels=[]
                        for j in range(6):
                            rgb=pic.getpixel((j%cols*tw+tw//2,40+j//cols*th+(th-36)//2))
                            channels.append(rgb.index(max(rgb)))
                        photos.append(channels)
        text_all="\n".join(texts)
        stream=req.get("stream",False);tools=req.get("tools",[])
        subsequent=req.get("messages",[])[begin+1:]
        invoked={f.get("function",{}).get("name") for m in subsequent for f in m.get("tool_calls") or []}
        record=dict(mode=mode,frames=photos,metadata="Video frames" in text_all and "duration" in text_all,
                    scope_denied="This turn asks for an answer or assessment." in text_all,tool_count=len(tools))
        self.server.results.append(record)
        answer="Fixture response "+mode+" complete."
        choice=None
        if stream and tools and mode in ("SCOPE-READ","SCOPE-WRITE") and "write_file" not in invoked:
            name="read_file" if "read_file" not in invoked else "write_file"
            arguments={"file_path":str(self.server.note)}
            if name=="write_file": arguments["content"]="optional change" if mode=="SCOPE-READ" else "requested change"
            choice={"id":"test_call_"+mode+name,"type":"function","function":{"name":name,"arguments":json.dumps(arguments)}}
        base={"id":"chatcmpl-isolated","created":1,"model":ALIAS}
        if stream:
            bits=([{"delta":{"role":"assistant","tool_calls":[{"index":0,**choice}]}},{"delta":{},"finish_reason":"tool_calls"}]
                 if choice else [{"delta":{"role":"assistant","content":answer}},{"delta":{},"finish_reason":"stop"}])
            body="".join("data: "+json.dumps({**base,"object":"chat.completion.chunk","choices":[{"index":0,**bit}]})+"\n\n" for bit in bits)
            self.send((body+"data: [DONE]\n\n").encode(),"text/event-stream")
        else:self.send(json.dumps({**base,"object":"chat.completion","choices":[{"index":0,"message":{"role":"assistant","content":answer},"finish_reason":"stop"}]}).encode())


def stop(proc):
    if proc is not None and proc.poll() is None:
        subprocess.run(["taskkill","/PID",str(proc.pid),"/T","/F"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                       creationflags=subprocess.CREATE_NO_WINDOW)
        proc.wait(timeout=12)


def main():
    runtime=prepare_runtime()
    with tempfile.TemporaryDirectory(dir=WORK,prefix="isolated-webview-video-",ignore_cleanup_errors=True) as path:
        tmp=Path(path);workspace=tmp/"workspace";workspace.mkdir();profile=tmp/"qwen";profile.mkdir()
        if CONNECTION:
            # The shipped getter is module-private. In this disposable test
            # runtime, expose only a way to discard the fixture's boot cache.
            # The actual app/profile is never instrumented and no token is exported.
            entry=json.loads((runtime/"local-profile.json").read_text(encoding="utf8"))["composer"]
            rel=Path("lib/web-shell/assets")/entry
            clone=tmp/"fixture-runtime"
            shutil.copytree(runtime,clone,copy_function=linked_copy,ignore=lambda folder,names:
                            {entry} if Path(folder)==(runtime/rel).parent else set())
            original=(runtime/rel).read_text(encoding="utf8")
            with (clone/rel).open("x",encoding="utf8") as out:
                out.write(original + "\nexport function clearFixtureBootCopy(){GP('',location.origin);return !q0(location.origin)}\n")
            runtime=clone
        note=workspace/"fixture.md";note.write_text("initial",encoding="utf8")
        cfgdir=APP.parent/"Qwen4-weight-transfer/desktop-profile" if STUDENT else APP/"state/qwen-desktop-profile"
        cfg=json.loads((cfgdir/"settings.json").read_text(encoding="utf-8-sig"))
        clip,duration=generated_clip(tmp,"phone" if STUDENT else "screen")
        rec=ThreadingHTTPServer(("127.0.0.1",0),Recorder);rec.results=[];rec.note=note
        threading.Thread(target=rec.serve_forever,daemon=True).start()
        endpoint=f"http://127.0.0.1:{rec.server_port}/v1"
        cfg["modelProviders"]["openai"]=[m for m in cfg["modelProviders"]["openai"] if m["id"]==ALIAS]
        cfg["modelProviders"]["openai"][0]["baseUrl"]=endpoint
        cfg["mcpServers"]={};cfg["tools"]={"approvalMode":"yolo","toolSearch":{"enabled":False}}
        cfg["hooks"]["UserPromptSubmit"][0]["hooks"]=[h for h in cfg["hooks"]["UserPromptSubmit"][0]["hooks"] if h["args"][-1].endswith("turn_scope.py")]
        spy=tmp/"scope-events.py";observations=tmp/"scope-events.jsonl"
        spy.write_text("""import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from turn_scope import run,intent
ev=json.load(sys.stdin);out=run(ev);specific=out.get('hookSpecificOutput',{});tool=ev.get('tool_name','')
row={'kind':ev.get('hook_event_name'),'pid':ev.get('prompt_id'),'tool':tool,'target':(ev.get('tool_input') or {}).get('name') if tool=='tool_call' else None,'has_original':bool(ev.get('submitted_prompt')),'legacy_has_fixture':'SCOPE-' in (ev.get('prompt') or ''),'readonly':intent(ev.get('submitted_prompt') or ev.get('prompt') or '')[0],'result':specific.get('permissionDecision')}
with open(sys.argv[2],'a',encoding='utf8') as f:f.write(json.dumps(row)+'\\n')
print(json.dumps(out))
""",encoding="utf8")
        for groups in cfg["hooks"].values():
            for group in groups:
                for hook in group["hooks"]:
                    if hook["args"][-1].endswith("turn_scope.py"):
                        hook["args"]=["-I","-B",str(spy),str(APP/"tools"),str(observations)]
        (profile/"settings.json").write_text(json.dumps(cfg),encoding="utf-8")
        (profile/"QWEN.md").write_bytes((cfgdir/"QWEN.md").read_bytes())
        daemon_port,cdp=port(),port();origin=f"http://127.0.0.1:{daemon_port}";token=secrets.token_hex(32)
        env=dict(os.environ,QWEN_HOME=str(profile),QWEN_SERVER_TOKEN=token,OPENAI_API_KEY="fixture",OPENAI_MODEL=ALIAS,
                 OPENAI_BASE_URL=endpoint,QWEN_LOCAL_DESKTOP="1",QWEN_TELEMETRY_ENABLED="false",
                 QWEN_CODE_MODELS_DEV_REFRESH="off",QWEN_CODE_SKIP_UPDATE_CHECK_ONCE="1",QWEN_CODE_DISABLE_PRECONNECT="1",
                 NODE_OPTIONS='--require "'+(APP/"tools/loopback-only.cjs").as_posix()+'"')
        env.pop("QWEN_LOCAL_ROUTE_LOG",None)
        log=(tmp/"daemon.log").open("wb")
        daemon=host=None
        try:
            daemon=subprocess.Popen([str(runtime/"node/node.exe"),str(runtime/"lib/cli-entry.js"),"serve","--port",str(daemon_port),
                                     "--hostname","127.0.0.1","--require-auth","--workspace",str(workspace),"--no-open"],
                                    cwd=workspace,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
            deadline=time.monotonic()+40
            while time.monotonic()<deadline:
                try:
                    with urlopen(Request(origin+"/health",headers={"Authorization":"Bearer "+token}),timeout=1):break
                except OSError: time.sleep(.2)
            else: raise RuntimeError("Isolated daemon failed to start")
            # No default user WebView/CDP target is ever used.
            host=subprocess.Popen([str(WORK/"webview2-test-host/FixtureHost.exe"),origin+"/#token="+token,str(tmp/"fresh-webview"),str(cdp)],
                                  stdout=subprocess.DEVNULL,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
            debug=f"http://127.0.0.1:{cdp}"
            deadline=time.monotonic()+30
            while time.monotonic()<deadline:
                try:
                    with urlopen(debug+"/json/list",timeout=1) as f:items=json.load(f)
                    if any(x.get("url","").startswith(origin+"/") for x in items): break
                except (OSError,ValueError):pass
                time.sleep(.15)
            else:raise RuntimeError("Isolated Windows WebView2 did not start")
            with sync_playwright() as pw:
                browser=pw.chromium.connect_over_cdp(debug)
                context=browser.contexts[0]
                page=context.pages[0] if context.pages else context.wait_for_event("page",timeout=15000)
                page.wait_for_url(origin+"/**",timeout=20000)
                assert page.url.startswith(origin+"/")
                page.set_default_timeout(15000)
                editor=page.locator('[contenteditable="true"]:visible,textarea:visible').first
                editor.wait_for(state="visible");requests=[];issues=[]
                page.on("request",lambda req:requests.append(urlsplit(req.url).path)
                        if not req.headers.get("x-qwen-video-check") else None)
                page.on("pageerror",lambda err:issues.append(str(err)[:180]))
                page.evaluate("""()=>{window._stages=[];new MutationObserver(()=>{
                  const n=document.querySelector('[data-local-video-progress] [role=status]');
                  if(n&&!window._stages.includes(n.textContent))window._stages.push(n.textContent);
                }).observe(document.body,{childList:true,subtree:true,characterData:true});
                const set=Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype,'src');
                Object.defineProperty(HTMLMediaElement.prototype,'src',{...set,set(v){if(this instanceof HTMLVideoElement&&String(v).startsWith('blob:'))return;set.set.call(this,v)}});
                }""")
                def confirmed():
                    check=Request(origin+"/local-media/connection-status",headers={
                        "Authorization":"Bearer "+token,"X-Qwen-Local-Attachment":"video"})
                    with urlopen(check,timeout=3) as r:return json.load(r)["confirmedComposers"]
                if CONNECTION:
                    end=time.monotonic()+12
                    while not confirmed() and time.monotonic()<end: page.wait_for_timeout(100)
                    assert confirmed()>0, "The live fixture composer did not complete its round trip."
                    # Cover both the consumed URL fragment and an emptied per-tab
                    # lookup. The real workspace client remains authenticated.
                    assert page.evaluate("async e=>(await import('/assets/'+e)).clearFixtureBootCopy()",entry)
                started=time.monotonic()
                # The isolated WebView's origin-private filesystem supplies a real
                # disk-backed File. No operating-system file chooser or personal directory is opened.
                with clip.open("rb") as f: data=f.read(clip.stat().st_size-32*1024**2-8)
                transfer=page.evaluate_handle("""async ({b,name})=>{const t=new DataTransfer();const bytes=Uint8Array.from(atob(b),c=>c.charCodeAt(0));
                  const root=await navigator.storage.getDirectory(),h=await root.getFileHandle(name,{create:true}),w=await h.createWritable();
                  await w.write(bytes);await w.write(new Uint8Array([2,0,0,8,102,114,101,101]));await w.truncate(bytes.length+32*1024*1024+8);await w.close();
                  t.items.add(await h.getFile());return t;}""",{"b":base64.b64encode(data).decode(),"name":clip.name})
                module=json.loads((runtime/"local-profile.json").read_text(encoding="utf8"))["media"]
                edges=page.evaluate("""async ({asset,dt,token})=>{
                  const {prepareDesktopMedia}=await import(asset);
                  const wrap=file=>({file,mediaType:file.type}), batch=xs=>({imageCandidates:[],fileCandidates:xs.map(wrap),rejected:[],claimed:true});
                  const mount=document.createElement('div'),anchor=document.createElement('div');mount.append(anchor);document.body.append(mount);
                  const client={requestRest:(p,init)=>fetch(p,{...init,headers:{...init.headers,Authorization:'Bearer '+token}})};
                  const space={baseUrl:location.origin,client};const host={container:anchor,workspace:()=>space};const notices=[];
                  try {
                    const ordinary=new File(['fixture note'],'keep.txt',{type:'text/plain'});
                    const broken=new File(['plain synthetic fixture bytes'],'broken.mp4',{type:'video/mp4'});
                    const failed=await prepareDesktopMedia(batch([broken,ordinary]),()=>false,(...a)=>notices.push(a),host);
                    const pending=prepareDesktopMedia(batch([dt.files[0]]),()=>false,(...a)=>notices.push(a),host);
                    const cancel=mount.querySelector('button');if(!cancel)throw new Error('Missing Cancel control');
                    cancel.click();const stopped=await pending;
                    return {files:failed.fileCandidates.map(x=>x.file.name),images:failed.imageCandidates.length,notices:notices.length,
                      cancelled:stopped.imageCandidates.length+stopped.fileCandidates.length,progress:mount.querySelectorAll('[data-local-video-progress]').length};
                  } finally {mount.remove();}
                }""",{"asset":"/assets/"+module,"dt":transfer,"token":token})
                assert edges=={"files":["keep.txt"],"images":0,"notices":1,"cancelled":0,"progress":0},edges
                requests.clear();started=time.monotonic()
                if not STUDENT:
                    picker=page.locator('input[type=file][hidden]').first
                    picker.evaluate("(el,dt)=>{el.files=dt.files;el.dispatchEvent(new Event('change',{bubbles:true}))}",transfer)
                else:
                    editor.dispatch_event("drop",{"dataTransfer":transfer})
                choose=page.get_by_role("button",name="Attach to message",exact=True)
                if choose.count():choose.evaluate("el=>el.click()")
                card=page.locator('[data-local-video-card]')
                try: card.first.wait_for(state="visible",timeout=38000)
                except Exception:
                    print("Isolated fixture UI:",ascii(page.locator("body").inner_text()[-1350:]),"page errors",issues,
                          "route count",requests.count("/local-media/video-frames"),flush=True);raise
                assert card.count()==1 and card.locator("img").count()==2
                assert card.locator("img").evaluate_all("(a)=>a.every(i=>i.complete&&i.naturalWidth>0&&i.naturalHeight>0)")
                assert requests.count("/local-media/video-frames")==1 and page.locator('[data-local-video-progress]').count()==0
                assert not page.locator('[data-web-shell-composer-files]').count()
                print("Windows WebView2",ALIAS,"attach to visual card in",round(time.monotonic()-started,2),"s;",
                      "observed progress updates",len(page.evaluate("window._stages")),flush=True)
                editor.fill("MEDIA-A. What changes in this synthetic clip?");editor.press("Enter")
                page.get_by_text("Fixture response MEDIA-A complete.",exact=True).last.wait_for(timeout=45000)
                delivery=next((r for r in rec.results if r["mode"]=="MEDIA-A" and r["frames"]),None)
                assert delivery and delivery["metadata"], [(r["mode"],len(r["frames"]),r["metadata"]) for r in rec.results]
                sequence=sum(delivery["frames"],[])
                assert len(sequence)==12 and set(sequence)=={0,1,2} and sorted(sequence)==sequence,sequence
                editor.fill("MEDIA-FOLLOW. Compare the beginning and the end again.");editor.press("Enter")
                page.get_by_text("Fixture response MEDIA-FOLLOW complete.",exact=True).last.wait_for(timeout=45000)
                assert any(r["mode"]=="MEDIA-FOLLOW" and r["frames"]==delivery["frames"] for r in rec.results)
                if CONNECTION:
                    # A real page remount followed by a fresh attachment in an
                    # existing synthetic conversation. Restore the *fixture*
                    # credential using the application's ordinary native boot.
                    previous=confirmed()
                    url=page.url.split("#",1)[0]
                    page.goto("about:blank")
                    page.goto(url+"#token="+token)
                    editor=page.locator('[contenteditable="true"]:visible,textarea:visible').first
                    editor.wait_for(state="visible")
                    # Web Shell can land on its welcome composer after navigating.
                    if not page.get_by_text("Fixture response MEDIA-FOLLOW complete.",exact=True).count():
                        row=page.get_by_text("MEDIA-A. What changes in this synthetic clip?",exact=True)
                        if row.count():row.first.evaluate("e=>e.click()")
                    page.get_by_text("Fixture response MEDIA-FOLLOW complete.",exact=True).last.wait_for(timeout=15000)
                    assert confirmed()>previous
                    assert page.evaluate("async e=>(await import('/assets/'+e)).clearFixtureBootCopy()",entry)
                    restored=page.evaluate_handle("""async name=>{const d=new DataTransfer();const r=await navigator.storage.getDirectory();
                      d.items.add(await (await r.getFileHandle(name)).getFile());return d}""",clip.name)
                    page.locator('input[type=file][hidden]').first.evaluate(
                        "(el,dt)=>{el.files=dt.files;el.dispatchEvent(new Event('change',{bubbles:true}))}",restored)
                    attach=page.get_by_role("button",name="Attach to message",exact=True)
                    if attach.count():attach.evaluate("e=>e.click()")
                    card=page.locator("[data-local-video-card]")
                    card.first.wait_for(state="visible",timeout=40000)
                    assert card.locator("img").count()==2 and card.locator("img").evaluate_all("(xs)=>xs.every(x=>x.complete&&x.naturalWidth>0)")
                    assert requests.count("/local-media/video-frames")==2
                    print("PASS",ALIAS,"fresh and restored composer with cleared bootstrap cache; live authenticated round trips:",
                          confirmed(),"; real synthetic frames delivered; cancelled and invalid items preserved their behavior.",flush=True)
                    return
                editor.fill("How tall is this cabinet without a scale? SCOPE-READ.");editor.press("Enter")
                page.get_by_text("Fixture response SCOPE-READ complete.",exact=True).last.wait_for(timeout=45000)
                events=[json.loads(l) for l in observations.read_text(encoding="utf8").splitlines()] if observations.exists() else []
                if note.read_text(encoding="utf-8")!="initial" or not any(e["result"]=="deny" for e in events):
                    print("Fixture scope diagnostic",events[-12:],"synthetic note:",note.read_text(encoding="utf8")[:50],
                          "synthetic request modes",[(r["mode"],r["tool_count"],r["scope_denied"]) for r in rec.results[-8:]],flush=True)
                    raise AssertionError("The fixture assessment did not produce a confirmed native write denial.")
                editor.fill("Update the fixture note now. SCOPE-WRITE.");editor.press("Enter")
                page.get_by_text("Fixture response SCOPE-WRITE complete.",exact=True).last.wait_for(timeout=45000)
                if note.read_text(encoding="utf-8").strip()!="requested change":
                    print("Authorized-write fixture diagnostics",observations.read_text(encoding="utf8")[-2200:],
                          [ (r["mode"],r["tool_count"]) for r in rec.results[-5:] ],flush=True)
                    raise AssertionError("Authorized fixture write missing.")
                print("PASS",ALIAS,"real thumbnails, one grouped clip, twelve ordered frames at the model boundary,"
                      " visual follow-up, native write denied on assessment and allowed on explicit update.",flush=True)
        finally:
            stop(host);stop(daemon);log.close();rec.shutdown();rec.server_close()


if __name__=="__main__": main()
