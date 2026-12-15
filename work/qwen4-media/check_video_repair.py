"""Only fresh colored-shape clips. Use an isolated Desktop profile and a loopback recorder."""
import base64
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
import secrets
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import urlsplit
from urllib.request import urlopen

from PIL import Image
from playwright.sync_api import sync_playwright

WORK = Path(__file__).resolve().parent
APP = WORK.parents[1] / "outputs/Qwen4-local"
sys.path.insert(0, str(APP / "tools"))
from desktop_runtime import prepare_runtime

CLI = WORK / "decoder-probe/ffmpeg-fixture.exe"
ALIAS = "qwen4-student-r1" if "--student" in sys.argv else "qwen4-local"
calls = []


def create_clips(scratch):
    colors = ("color=c=black:s=192x112:r=12:d=3,"
              "drawbox=w=iw:h=ih:color=red:t=fill:enable='lt(t,1)',"
              "drawbox=w=iw:h=ih:color=lime:t=fill:enable='between(t,1,1.999)',"
              "drawbox=w=iw:h=ih:color=blue:t=fill:enable='gte(t,2)',"
              "drawbox=x=8:y=8:w=18:h=18:color=white:t=fill")
    created = {}
    for name, extra in [
        ("new-colored-shapes.mp4", ["-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p","-movflags","+faststart"]),
        ("new-colored-shapes.mov", ["-c:v","libx265","-preset","ultrafast","-pix_fmt","yuv420p10le","-tag:v","hvc1",
                                    "-x265-params","pools=1:frame-threads=1:log-level=error"]),
        ("new-streaming-shapes.webm", ["-c:v","libvpx-vp9","-deadline","realtime","-cpu-used","8","-live","1"]),
    ]:
        out = scratch / name
        subprocess.run([str(CLI),"-hide_banner","-loglevel","error","-f","lavfi","-i",colors,
                        "-an","-threads","1",*extra,str(out)],check=True,timeout=25,
                       stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
        created[out.suffix] = out
    portrait = scratch / "new-rotated-shapes.mov"
    subprocess.run([str(CLI),"-hide_banner","-loglevel","error","-display_rotation:v:0","90",
                    "-i",str(created[".mov"]),"-map","0:v:0","-c","copy",str(portrait)],check=True,timeout=15,
                   stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    created["-rotated.mov"] = portrait
    return created


class Recorder(BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def send(self, data, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try: self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError): pass

    def do_GET(self):
        self.send(json.dumps({"object":"list","data":[{"id":ALIAS,"object":"model"}]}).encode(),"application/json")

    def do_POST(self):
        data=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        text, sheets = [], []
        for m in data.get("messages", []):
            c=m.get("content")
            if isinstance(c,str): text.append(c)
            if not isinstance(c,list): continue
            for part in c:
                if part.get("type")=="text": text.append(part.get("text",""))
                if part.get("type")!="image_url": continue
                raw=base64.b64decode(part["image_url"]["url"].split(",",1)[1],validate=True)
                with Image.open(io.BytesIO(raw)) as image:
                    rgb=image.convert("RGB")
                    # Only the approved fixture is submitted in this isolated profile.
                    colors=[]
                    for y in range(80,rgb.height,148):
                        for x in range(110,rgb.width,224):
                            pixel=rgb.getpixel((x,y))
                            if max(pixel)>90: colors.append(max(range(3),key=lambda i:pixel[i]))
                    sheets.append({"size":list(rgb.size),"colors":colors,"sha":hashlib.sha256(raw).hexdigest()})
        text="\n".join(text)
        calls.append({"sheets":sheets,"named_times":"Video frames" in text and "duration" in text,
                      "fake_text_file":"-unreadable.txt" in text or "-timeline.txt" in text,
                      "first":"Check the new fixture" in text,"followup":"Compare those fixture frames" in text})
        reply="Follow-up delivery confirmed." if calls[-1]["followup"] else "Video delivery confirmed."
        base={"id":"chatcmpl-local-fixture","model":ALIAS,"created":1}
        if data.get("stream"):
            records=[{"delta":{"role":"assistant","content":reply}},{"delta":{},"finish_reason":"stop"}]
            body="".join("data: "+json.dumps({**base,"object":"chat.completion.chunk","choices":[{"index":0,**r}]})+"\n\n" for r in records)
            self.send((body+"data: [DONE]\n\n").encode(),"text/event-stream")
        else:
            self.send(json.dumps({**base,"object":"chat.completion","choices":[{"index":0,"message":{"role":"assistant","content":reply},"finish_reason":"stop"}]}).encode(),"application/json")


def main():
    rt=prepare_runtime()
    receipt=json.loads((rt/"local-profile.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(dir=WORK,prefix="fresh-video-check-") as temp:
        scratch=Path(temp)
        clips=create_clips(scratch)
        workspace=scratch/"empty-workspace"; profile=scratch/"empty-profile"
        workspace.mkdir();profile.mkdir()
        recorder=ThreadingHTTPServer(("127.0.0.1",0),Recorder)
        threading.Thread(target=recorder.serve_forever,daemon=True).start()
        model_url=f"http://127.0.0.1:{recorder.server_port}/v1"
        owner=APP.parent/"Qwen4-weight-transfer/desktop-profile" if "--student" in sys.argv else APP/"state/qwen-desktop-profile"
        cfg=json.loads((owner/"settings.json").read_text(encoding="utf-8"))
        cfg["modelProviders"]["openai"]=[m for m in cfg["modelProviders"]["openai"] if m["id"]==ALIAS]
        cfg["modelProviders"]["openai"][0]["baseUrl"]=model_url
        cfg["mcpServers"]={};cfg["hooks"]={}
        (profile/"settings.json").write_text(json.dumps(cfg),encoding="utf-8")
        with socket.socket() as sock: sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        origin=f"http://127.0.0.1:{port}";token=secrets.token_hex(32)
        env=dict(os.environ,QWEN_HOME=str(profile),QWEN_SERVER_TOKEN=token,OPENAI_BASE_URL=model_url,OPENAI_MODEL=ALIAS,OPENAI_API_KEY="fixture",
                 QWEN_LOCAL_DESKTOP="1",QWEN_TELEMETRY_ENABLED="false",QWEN_CODE_MODELS_DEV_REFRESH="off",
                 QWEN_USAGE_STATISTICS_ENABLED="false",QWEN_CODE_SKIP_UPDATE_CHECK_ONCE="1",QWEN_CODE_DISABLE_PRECONNECT="1",
                 NODE_OPTIONS='--require "'+(APP/"tools/loopback-only.cjs").as_posix()+'"')
        env.pop("QWEN_LOCAL_ROUTE_LOG",None)
        daemon=subprocess.Popen([str(rt/"node/node.exe"),str(rt/"lib/cli-entry.js"),"serve","--port",str(port),
                                 "--hostname","127.0.0.1","--require-auth","--workspace",str(workspace),"--no-open"],cwd=workspace,env=env,
                                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            until=time.monotonic()+40
            while time.monotonic()<until:
                try:
                    with urlopen(origin,timeout=.5): break
                except OSError: time.sleep(.15)
            else: raise RuntimeError("Isolated Desktop failed to start.")
            with sync_playwright() as pw:
                browser=pw.chromium.launch(channel="msedge",headless=True,args=["--disable-background-networking"])
                ctx=browser.new_context(viewport={"width":1280,"height":850},service_workers="block")
                external=[]
                def restrict(route):
                    host=urlsplit(route.request.url).hostname
                    if host and host not in ("127.0.0.1","localhost"):
                        external.append(host);route.abort()
                    else:route.continue_()
                ctx.route("**/*",restrict)
                page=ctx.new_page()
                workers=[]
                page.on("worker",lambda worker:workers.append(worker.url))
                page.goto(origin+"/#token="+token);page.set_default_timeout(15000)
                editor=page.locator('[contenteditable="true"]:visible,textarea:visible').first
                editor.wait_for(state="visible")
                for ext,p in clips.items():
                    info=page.evaluate("""async ({url,media,codecs,bytes,ext})=>{
                      const {softwareVideo}=await import(url);const {sampleTimes}=await import(media);
                      const b=Uint8Array.from(atob(bytes),c=>c.charCodeAt(0));
                      const file=new File([b],'colors'+ext);let decoded;
                      try {decoded=await softwareVideo(file,sampleTimes,()=>false)} catch(error) {
                        const {FFmpeg}=await import(codecs+'/ffmpeg/index.js');const ff=new FFmpeg(),logs=[];
                        ff.on('log',e=>logs.push(e.message)); await ff.load({coreURL:location.origin+codecs+'/core/ffmpeg-core.js',wasmURL:location.origin+codecs+'/core/ffmpeg-core.wasm'});
                        await ff.createDir('/i');const mounted=await ff.mount('WORKERFS',{blobs:[{name:'clip'+ext,data:file}]},'/i');
                        const rc=await ff.ffprobe(['-v','warning','-protocol_whitelist','file,pipe','-select_streams','V:0','-show_entries','stream=index,width,height,duration,start_time,avg_frame_rate:format=duration,start_time','-of','json','-o','/test.json','/i/clip'+ext]);
                        let details='';try{details=await ff.readFile('/test.json','utf8')}catch{}ff.terminate();throw new Error(error.message+'; fixture probe '+JSON.stringify({mounted,rc,logs:logs.slice(-12),details}).slice(0,2600));
                      }
                      const colors=[], size=[decoded.frames[0].bitmap.width, decoded.frames[0].bitmap.height];
                      for(const f of decoded.frames){const c=new OffscreenCanvas(1,1);const g=c.getContext('2d');
                        g.drawImage(f.bitmap,0,0,1,1);const rgb=Array.from(g.getImageData(0,0,1,1).data).slice(0,3);
                        colors.push(rgb.indexOf(Math.max(...rgb)));f.bitmap.close();}
                      return {duration:decoded.duration,times:decoded.frames.map(x=>x.time), colors, size};
                    }""",{"url":"/assets/"+receipt["softwareVideo"],"media":"/assets/"+receipt["media"],"codecs":"/assets/"+receipt["videoCodecs"],
                          "bytes":base64.b64encode(p.read_bytes()).decode(),"ext":ext})
                    assert 2.8<info["duration"]<3.2 and info["times"]==sorted(info["times"]) and info["times"][-1]>2.9, info
                    assert info["colors"]==sorted(info["colors"]) and set(info["colors"])=={0,1,2},info
                    if ext=="-rotated.mov": assert info["size"][0]<info["size"][1],info
                    print("Local software decoder",ext,json.dumps(info),flush=True)
                before=len(workers)
                normal=page.evaluate("""async ({asset,b64})=>{
                  const {prepareDesktopMedia}=await import(asset),msgs=[];
                  const file=new File([Uint8Array.from(atob(b64),c=>c.charCodeAt(0))],'normal-fixture.mp4',{type:'video/mp4'});
                  const r=await prepareDesktopMedia({fileCandidates:[{file,mediaType:file.type}],imageCandidates:[],rejected:[],claimed:true},
                    ()=>false,(...x)=>msgs.push(x));
                  return {mimes:r.fileCandidates.map(c=>c.file.type),names:r.fileCandidates.map(c=>c.file.name),msgs};
                }""",{"asset":"/assets/"+receipt["media"],"b64":base64.b64encode(clips[".mp4"].read_bytes()).decode()})
                assert len(normal["mimes"])==2 and set(normal["mimes"])=={"image/jpeg"} and not normal["msgs"],normal
                print("Ordinary MP4 attachment:", "local software" if any("ffmpeg/worker.js" in u for u in workers[before:]) else "WebView fast path",
                      "and two named JPEG sheets.",flush=True)
                # Reproduce the actual category in the saved text diagnostic.
                page.evaluate("""()=>{const d=Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype,'src');
                  Object.defineProperty(HTMLMediaElement.prototype,'src',{...d,set(v){if(this instanceof HTMLVideoElement&&String(v).startsWith('blob:'))return;d.set.call(this,v)}})}""")
                proof=page.evaluate("""async ({asset})=>{const {prepareDesktopMedia}=await import(asset);
                  const text=new File(['a legitimate text attachment'],'notes.txt',{type:'text/plain'});
                  const broken=new File(['invalid test data'],'broken.mp4',{type:'video/mp4'});
                  const notices=[];const x=await prepareDesktopMedia({imageCandidates:[],fileCandidates:
                    [text,broken].map(file=>({file,mediaType:file.type})),rejected:[],claimed:true},()=>false,(level,msg)=>notices.push([level,msg]));
                  return {files:x.fileCandidates.map(c=>c.file.name),images:x.imageCandidates.length,notices};}""",
                                    {"asset":"/assets/"+receipt["media"]})
                assert proof["files"]==["notes.txt"] and proof["images"]==0 and len(proof["notices"])==1,proof
                picker=page.evaluate_handle("""arg=>{const bytes=Uint8Array.from(atob(arg),c=>c.charCodeAt(0));
                  const size=9*1024*1024, header=new Uint8Array([0,144,0,8,102,114,101,101]);
                  const dt=new DataTransfer();dt.items.add(new File([bytes,header,new Uint8Array(size)],'synthetic-colors.mp4',{type:'video/mp4'}));return dt;}""",
                                            base64.b64encode(clips[".mp4"].read_bytes()).decode())
                editor.fill("Check the new fixture in chronological order.")
                editor.dispatch_event("drop",{"dataTransfer":picker})
                choice=page.get_by_role("button",name="Attach to message",exact=True)
                if choice.count():choice.click()
                try:page.locator("[data-local-video-card]").first.wait_for(state="visible",timeout=45000)
                except Exception:
                    print("Isolated composer text:",ascii(page.locator("body").inner_text()[-1450:]),flush=True);raise
                editor.press("Enter")
                page.get_by_text("Video delivery confirmed.",exact=False).last.wait_for(timeout=50000)
                first=next((r for r in calls if r["first"] and r["sheets"]),None)
                assert first and first["named_times"] and not first["fake_text_file"],calls
                colors=[channel for sheet in first["sheets"] for channel in sheet["colors"]]
                assert set(colors)=={0,1,2} and sorted(colors)==colors, colors
                editor.fill("Compare those fixture frames again.");editor.press("Enter")
                page.get_by_text("Follow-up delivery confirmed.",exact=False).last.wait_for(timeout=35000)
                follow=next(r for r in calls if r["followup"] and r["sheets"])
                assert [s["sha"] for s in first["sheets"]]==[s["sha"] for s in follow["sheets"]]
                assert not external,external
                print("PASS",ALIAS,"WebView stall recovered; >8 MiB dropped video delivered as",len(first["sheets"]),
                      "JPEG sheets with timestamps; RGB sequence",colors,"; follow-up retained pixels; invalid file stayed out of chat.",flush=True)
                browser.close()
        finally:
            if daemon.poll() is None:
                subprocess.run(["taskkill","/pid",str(daemon.pid),"/t","/f"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                               creationflags=subprocess.CREATE_NO_WINDOW)
            daemon.wait(timeout=15);recorder.shutdown();recorder.server_close()


if __name__=="__main__": main()
