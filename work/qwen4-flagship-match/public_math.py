"""Run Qwen on the exact six historical user messages selected by the archive lock."""
import json,re,time
import requests
from projects import HERE,OUT,LOCAL
from run import read,put,sha,clock_entry

def extract(s):
    matches=re.findall(r"\\boxed\s*\{\s*(?:\\(?:text|mathrm)\s*\{\s*)?([0-9]{1,3})\s*\}?\s*\}",s)
    if matches:return int(matches[-1]),"boxed integer"
    lines=[x.strip() for x in s.strip().splitlines() if x.strip()]
    if lines:
        m=re.fullmatch(r"[\s$\x60*]*(?:(?:the )?(?:final )?answer(?: is|:| =)?\s*)?([0-9]{1,3})[\s$.*\x60]*",lines[-1],re.I)
        if m:return int(m[1]),"unambiguous final line"
    return None,"unparsed"
def main():
    protocol=read(OUT/"public-math-lock.json");dataset=read(HERE/"archives/math-tasks.json")
    for ident in protocol["six_preselected_ids"]:
        s=str(ident);case=dataset[s];p=HERE/"runs/public_math/qwen"/(s+".json")
        if p.exists():continue
        assert sha(case["prompt"])==case["prompt_sha256"]
        env=clock_entry()
        body={"model":LOCAL,"messages":[{"role":"user","content":case["prompt"]}],"temperature":1,"seed":107731,"max_tokens":32000,
              "reasoning_effort":"high","thinking_budget":31000,"chat_template_kwargs":{"enable_thinking":True},"stream":True,"stream_options":{"include_usage":True}}
        client=requests.Session();client.trust_env=False;t=time.monotonic();parts=[];usage={};finish=None;model=None
        with client,client.post("http://127.0.0.1:8097/v1/chat/completions",json=body,stream=True,timeout=(8,905)) as r:
            r.raise_for_status()
            for line in r.iter_lines(chunk_size=256):
                if time.monotonic()-t>=900:finish="time_limit";break
                if not line.startswith(b"data:"):continue
                data=line[5:].strip()
                if data==b"[DONE]":break
                v=json.loads(data);model=v.get("model") or model;usage=v.get("usage") or usage
                for c in v.get("choices",[]):
                    parts.append((c.get("delta") or {}).get("content") or "");finish=c.get("finish_reason") or finish
        assert model==LOCAL
        answer=re.sub(r"<think\b[^>]*>.*?(?:</think>|$)","","".join(parts),flags=re.I|re.S).strip()
        parsed,mode=extract(answer);correct=finish=="stop" and parsed==case["answer"]
        put(p,{"id":s,"arm":"qwen","model":model,"prompt_sha256":case["prompt_sha256"],"answer":answer,"parsed":parsed,"integer_key":case["answer"],
               "correct":correct,"parse_method":mode,"admission":env,"usage":usage,"finish":finish,"seconds":round(time.monotonic()-t,3)})
        print("Public Opus-matched math item",s,finish,"seconds",round(time.monotonic()-t),flush=True)
    print("GPU_REQUESTS_FINISHED",flush=True)
if __name__=="__main__":main()
