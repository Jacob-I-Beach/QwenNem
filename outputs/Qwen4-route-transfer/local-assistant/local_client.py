"""Loopback-only streaming client. Retain answer text, tool calls and numerical telemetry."""
import ipaddress
import json
import time
from urllib.parse import urlparse
from urllib.request import build_opener,ProxyHandler,Request
from urllib.error import HTTPError

class LocalClient:
    def __init__(self,base):
        base=base.rstrip("/")
        host=urlparse(base)
        if host.scheme!="http" or host.hostname not in ("127.0.0.1","localhost","::1") or host.username or host.password or host.path or host.query or host.fragment:
            raise ValueError("Expected a local HTTP inference endpoint.")
        self.base=base
        self.client=build_opener(ProxyHandler({}))

    def chat(self,messages,tools,high,cap,timeout=200):
        args={"model":"qwen4-local","messages":messages,"temperature":0,"seed":731204,
              "max_tokens":cap,"reasoning_effort":"high" if high else "none",
              "chat_template_kwargs":{"enable_thinking":bool(high)},"stream":True,"stream_options":{"include_usage":True}}
        if high:args["thinking_budget"]=min(750,max(1,cap-300))
        if tools:args.update(tools=tools,tool_choice="auto",parallel_tool_calls=False)
        req=Request(self.base+"/v1/chat/completions",data=json.dumps(args,ensure_ascii=False).encode(),headers={"Content-Type":"application/json"})
        start=time.perf_counter();first=None;pieces=[];calls={};usage={};timings={};finish=None
        try:
            response=self.client.open(req,timeout=timeout)
        except HTTPError as exc:
            raise RuntimeError(f"Local service returned HTTP {exc.code}: {exc.read(450).decode(errors='replace')}") from exc
        with response:
            for raw in response:
                if time.perf_counter()-start>timeout:raise TimeoutError("Local response exceeded its time budget")
                if not raw.startswith(b"data:"):continue
                packet=raw[5:].strip()
                if packet==b"[DONE]":break
                event=json.loads(packet)
                if event.get("error"):raise RuntimeError("Local service reported a streaming error")
                usage.update(event.get("usage") or {});timings.update(event.get("timings") or {})
                for choice in event.get("choices",[]):
                    delta=choice.get("delta") or {};content=delta.get("content") or ""
                    if first is None and (content.strip() or delta.get("tool_calls")):first=time.perf_counter()-start
                    if content:pieces.append(content)
                    for item in delta.get("tool_calls") or []:
                        call=calls.setdefault(item.get("index",0),{"id":"","type":"function","function":{"name":"","arguments":""}})
                        if item.get("id"):call["id"]=item["id"]
                        for key,val in (item.get("function") or {}).items():
                            if key in ("name","arguments") and val:call["function"][key]+=val
                    finish=choice.get("finish_reason") or finish
        if "completion_tokens" not in usage:raise RuntimeError("The server omitted token usage")
        msg={"role":"assistant","content":"".join(pieces)}
        if calls:
            msg["tool_calls"]=[v for _,v in sorted(calls.items())]
            for i,call in enumerate(msg["tool_calls"]):call["id"]=call["id"] or "call_"+str(i)
            msg["content"]=msg["content"] or None
        return msg,{"wall_s":time.perf_counter()-start,"first_s":first,"finish":finish,"usage":usage,"timings":timings}

    def reset(self):
        req=Request(self.base+"/slots/0?action=erase",data=b"{}",headers={"Content-Type":"application/json"})
        with self.client.open(req,timeout=10) as r:return json.load(r)
