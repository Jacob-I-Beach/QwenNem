"""Invoke the installed Qwen Code client through the existing loopback-only guard."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import time
import psutil
import requests

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
APP=ROOT/"outputs/Qwen4-local"
URL="http://127.0.0.1:8097"
INITIAL_SECONDS=180
REVIEW_SECONDS=150
SEED=731204

def no_proxy():
    session=requests.Session()
    session.trust_env=False
    return session

def clear_slot():
    with no_proxy() as s:
        for _ in range(60):
            h=s.get(URL+"/health",timeout=3).json()
            if h.get("status")=="ok" and not h.get("waiting",0):break
            time.sleep(1)
        else:raise RuntimeError("The test server is busy")
        r=s.post(URL+"/slots/0?action=erase",json={},timeout=15)
        r.raise_for_status()
        return r.json()

def profile(home,thinking):
    effort="high" if thinking else "none"
    home.mkdir(parents=True,exist_ok=True)
    data={"privacy":{"usageStatisticsEnabled":False},"telemetry":{"enabled":False,"logPrompts":False},
          "model":{"name":"qwen4-local","catalogRefresh":False},
          "modelProviders":{"openai":[{"id":"qwen4-local","name":"Local workflow model","envKey":"OPENAI_API_KEY",
                "baseUrl":URL+"/v1","generationConfig":{"contextWindowSize":24576,"maxRetries":0,
                "samplingParams":{"temperature":0,"max_tokens":2048,"seed":SEED},
                "extra_body":{"reasoning_effort":effort,"chat_template_kwargs":{"enable_thinking":thinking},
                              "thinking_budget":512 if thinking else 0}}}]},
          "mcpServers":{}}
    (home/"settings.json").write_text(json.dumps(data),encoding="utf-8")

def launch(workspace,logs,prompt,thinking,seconds,turns):
    logs.mkdir(parents=True,exist_ok=True)
    home=logs/"profile";profile(home,thinking)
    route_log=logs/"route.jsonl";wire_log=logs/"wire.jsonl"
    guard=(APP/"tools/loopback-only.cjs").as_posix();audit=(HERE/"wire-audit.cjs").as_posix()
    env=os.environ.copy()
    env.update(QWEN_HOME=str(home),QWEN_RUNTIME_DIR=str(home/"runtime"),
               QWEN_USAGE_STATISTICS_ENABLED="false",QWEN_TELEMETRY_ENABLED="false",
               QWEN_CODE_MODELS_DEV_REFRESH="off",QWEN_CODE_DISABLE_PRECONNECT="1",QWEN_CODE_SKIP_UPDATE_CHECK_ONCE="1",
               QWEN_CODE_DISABLE_CRON="1",QWEN_CODE_DISABLE_LSP="1",
               OPENAI_API_KEY="local-placeholder",OPENAI_BASE_URL=URL+"/v1",
               NODE_OPTIONS=f'--require "{guard}" --require "{audit}"',QWEN_LOCAL_ROUTE_LOG=str(route_log),
               QWEN_STUDY_WIRE_LOG=str(wire_log))
    cmd=[shutil.which("node"),"--expose-gc",str(APP/"qwen-code/cli.js"),"--auth-type","openai","--openai-api-key",
         "local-placeholder","--openai-base-url",URL+"/v1","--model","qwen4-local","--telemetry=false","--core-tools",
         "list_directory","read_file","glob","grep_search","write_file","edit","--exclude-tools","run_shell_command",
         "web_fetch","web_search","read_mcp_resource","agent","send_message","--approval-mode","default",
         "--chat-recording=false","--output-format","stream-json","--max-session-turns",str(turns),
         "--max-wall-time",str(max(1,int(seconds)-2))+"s","--allowed-tools","read_file","list_directory","glob",
         "grep_search","edit","write_file","--prompt",prompt]
    stdout=logs/"stream.jsonl";stderr=logs/"stderr.txt";timed_out=False
    start=time.monotonic()
    with stdout.open("wb") as so,stderr.open("wb") as se:
        proc=subprocess.Popen(cmd,cwd=workspace,env=env,stdout=so,stderr=se,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:proc.wait(timeout=max(.05,seconds-(time.monotonic()-start)))
        except subprocess.TimeoutExpired:
            timed_out=True
            try:children=psutil.Process(proc.pid).children(recursive=True)
            except psutil.Error:children=[]
            proc.kill()
            for child in children:
                try:child.kill()
                except psutil.Error:pass
            proc.wait(timeout=5)
    elapsed=time.monotonic()-start
    events=[]
    for line in stdout.read_text(encoding="utf-8",errors="replace").splitlines():
        try:
            event=json.loads(line)
            if isinstance(event,dict):events.append(event)
        except ValueError:pass
    results=[e for e in events if e.get("type")=="result"]
    final=results[-1] if results else {}
    calls=[];reasoning_chars=0;tokens=0;requests_made=0
    for event in events:
        if event.get("type")!="assistant":continue
        message=event.get("message",{})
        usage=message.get("usage") or {}
        if usage:tokens+=usage.get("output_tokens",0);requests_made+=1
        for block in message.get("content",[]):
            if not isinstance(block,dict):continue
            if block.get("type")=="thinking":reasoning_chars+=len(block.get("thinking",""))
            if block.get("type")=="tool_use":
                inp=block.get("input") or {}
                calls.append({"tool":block.get("name"),"file":str(inp.get("file_path") or inp.get("path") or inp.get("filename") or "")[-200:],
                              "subtool":inp.get("name") or inp.get("tool_name")})
    wire=[json.loads(l) for l in wire_log.read_text().splitlines()] if wire_log.exists() else []
    route=[json.loads(l) for l in route_log.read_text().splitlines()] if route_log.exists() else []
    return {"seconds":round(elapsed,3),"exit":proc.returncode,"timeout":timed_out or proc.returncode==55,
            "final":str(final.get("result") or ""),"turns":final.get("num_turns",requests_made),
            "tokens":(final.get("usage") or {}).get("output_tokens",tokens),"tools":calls,
            "reason_chars":reasoning_chars,"requests":wire,"routes":sorted({(e["kind"],e["target"]) for e in route})}
