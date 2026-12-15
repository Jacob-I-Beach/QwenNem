"""One loopback measurement gateway. Only forwards active, synthetic study conversations."""
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import time
from common import LAB, PORT, get

LOG_LOCK=threading.Lock()

def emit(record):
    with LOG_LOCK, (LAB/"wire.jsonl").open("a",encoding="utf-8") as f:
        f.write(json.dumps(record,ensure_ascii=False)+"\n")

class LocalHandler(BaseHTTPRequestHandler):
    def log_message(self,*_):
        pass
    def obj(self,code,data):
        body=json.dumps(data).encode()
        self.send_response(code);self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
    def do_GET(self):
        if self.path.rstrip("/").endswith("/models"):
            self.obj(200,{"object":"list","data":[{"id":"qwen4-local","object":"model","owned_by":"local"}]})
        elif self.path in ("/health","/"):
            self.obj(200,{"status":"ok"})
        else:self.obj(404,{"error":"unknown route"})
    def do_POST(self):
        if self.path.split("?")[0]!="/v1/chat/completions":
            self.obj(404,{"error":"Unknown research route"});return
        try:
            body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            active=get(LAB/"active.json")
        except (OSError,ValueError,KeyError):
            self.obj(400,{"error":{"message":"No valid active task"}});return
        names=[v.get("function",{}).get("name","") for v in body.get("tools",[])]
        marker=active.get("marker")
        eligible=bool(marker and any(marker in str(m.get("content","")) for m in body.get("messages",[]) if m.get("role")=="user"))
        if not eligible or time.time() >= active.get("until",0):
            emit({"event":"unscored_request","time":time.time(),"trial":active.get("trial"),"tools":len(names),"marker_present":eligible})
            self.obj(400,{"error":{"message":"Auxiliary inference is outside the active trial"}});return
        high=active["high"]
        body.update(model="qwen4-local",temperature=0,seed=731204,stream=True,
                    max_tokens=2048,reasoning_effort="high" if high else "none",thinking_budget=768 if high else 0)
        body.pop("max_completion_tokens",None)
        body["chat_template_kwargs"]={**(body.get("chat_template_kwargs") or {}),"enable_thinking":high}
        body["stream_options"]={**(body.get("stream_options") or {}),"include_usage":True}
        trial=active["trial"]; t=time.time(); call_id=time.monotonic_ns()
        meta={"trial":trial,"call_id":str(call_id),"start":t,"model":body["model"],"effort":body["reasoning_effort"],
              "budget":body["thinking_budget"],"enabled":high,"max_tokens":2048,"tool_names":names,"n_messages":len(body["messages"])}
        emit({"event":"request",**meta})
        usage={};thinking=0;visible=0;finish=None;first=None;timings={};error=None
        upstream=http.client.HTTPConnection("127.0.0.1",18187,timeout=max(2,active["until"]-time.time()+4))
        begun=False
        try:
            upstream.request("POST","/v1/chat/completions",body=json.dumps(body,ensure_ascii=False).encode(),
                             headers={"Content-Type":"application/json","Accept":"text/event-stream"})
            response=upstream.getresponse()
            if response.status!=200:
                error="upstream_http_"+str(response.status)
                self.obj(response.status,{"error":{"message":error}});return
            self.send_response(200); self.send_header("Content-Type","text/event-stream")
            self.send_header("Cache-Control","no-cache");self.send_header("Connection","close");self.end_headers();begun=True
            while True:
                line=response.readline()
                if not line:break
                if time.time()>=active["until"]:
                    error="study_deadline";break
                if line.startswith(b"data:"):
                    raw=line[5:].strip()
                    if raw!=b"[DONE]":
                        try:d=json.loads(raw)
                        except ValueError:d={}
                        usage.update(d.get("usage") or {});timings.update(d.get("timings") or {})
                        for item in d.get("choices",[]):
                            delta=item.get("delta") or {}
                            thinking+=len(delta.get("reasoning_content") or delta.get("reasoning") or "")
                            visible+=len(delta.get("content") or "")
                            if first is None and (delta.get("content") or delta.get("tool_calls")):first=time.time()-t
                            finish=item.get("finish_reason") or finish
                self.wfile.write(line)
                if line in (b"\n",b"\r\n"):self.wfile.flush()
        except (OSError,http.client.HTTPException) as e:
            error=type(e).__name__
            if not begun:
                try:self.obj(502,{"error":{"message":error}})
                except OSError:pass
        finally:
            upstream.close()
            emit({"event":"end","trial":trial,"call_id":str(call_id),"stop":time.time(),"usage":usage,"timings":timings,
                  "reasoning_characters":thinking,"visible_characters":visible,"first_visible_or_tool_s":first,
                  "finish":finish,"error":error})

def start_gateway():
    httpd=ThreadingHTTPServer(("127.0.0.1",PORT),LocalHandler)
    httpd.daemon_threads=True
    threading.Thread(target=httpd.serve_forever,daemon=True).start()
    return httpd
