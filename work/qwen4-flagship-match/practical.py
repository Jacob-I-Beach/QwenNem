"""Prospectively extend the headroom diagnostic to the whole original target.

The frozen primary experiment stays untouched. The two predeclared GPT-5 repeats are reused.
"""
import inspect,sys,time
from pathlib import Path
from unittest.mock import patch
import requests
import run,gpt5_arm
from environment import field
from projects import HERE,OUT

def design():
    path=OUT/"headroom-extension.json";p=run.read(OUT/"protocol.json")
    if not path.exists():
        assert not list((HERE/"runs/full_headroom").glob("*/*.json"))
        run.put(path,{"frozen_epoch":time.time(),"original_protocol_sha256":run.fsha(OUT/"protocol.json"),"code_sha256":run.fsha(Path(__file__)),
            "reason":"Many original GPT-5 High attempts exhausted the 2,048-output-per-call limit. Use every project, including initial successes, to estimate a less constrained target before endpoint retirement.",
            "short":"Identical 8,192 per-call, 12,288 total output and 150 s, for original GPT-5 High and Qwen High. Independent runs except identical predeclared headroom receipts.",
            "long":"Same full archives and one terminal action. GPT-5 receives 8,192. The deployed 135,168 context cannot accommodate 8,192 extra tokens on the full input, so retain Qwen's observed full-context response, its finish reason and 2,048 cap. Both Qwen full archive generations ended naturally.",
            "budget":"Total hosted inference ceiling stays at $5, including GPT-4.1 and smoke calls.",
            "tasks":p["order"],"primary_results_retained":True,"selection":"All 18 GPT-5 and all 16 ordinary-length Qwen projects; Qwen's two primary long receipts remain explicit carry-forwards."})
    return run.read(path)
def local_worker():
    src=inspect.getsource(run.execute_case)
    for old,new in (("2048 if long else 6144","8192 if long else 12288"),("min(2048,total_limit-total_tokens)","min(8192,total_limit-total_tokens)")):
        assert src.count(old)==1;src=src.replace(old,new)
    ctx=dict(vars(run));exec(compile(src,"<wider-short-project-caps>","exec"),ctx);return ctx["execute_case"]
def main(arm):
    plan=design();cs={c["id"]:c for c in run.read(HERE/"sealed/cases.json")}
    from grade_code import Grader
    grader=Grader();worker=local_worker()
    for key in plan["tasks"]:
        dest=HERE/"runs/full_headroom"/arm/(key+".json")
        if dest.exists():continue
        c=cs[key];reuse=None
        if arm=="qwen" and c["kind"]=="long":reuse=HERE/"runs/primary/qwen"/(key+".json")
        if arm=="gpt5" and (old:=HERE/"runs/headroom/gpt5"/(key+".json")).exists():reuse=old
        if reuse:
            r=run.read(reuse);r["reused_from"]=str(reuse.relative_to(HERE).as_posix())
        else:
            for t in range(3):
                try:
                    if arm=="gpt5":
                        gpt5_arm.RELAXED=True;r=gpt5_arm.act(c,"primary",grader,True)
                    elif arm=="qwen":r=worker(c,arm,"primary",grader)
                    else:raise ValueError(arm)
                    break
                except (RuntimeError,requests.RequestException) as e:
                    run.append(HERE/"transport-errors.jsonl",{"arm":arm,"case":key,"condition":"full_headroom","attempt":t+1,"error":str(e)[:200]})
                    if t==2 or "cap reached" in str(e):raise
                    time.sleep(12 if t==0 else 25)
        r["condition"]="full_headroom";run.put(dest,r)
        print(arm,"wider cap",key,r["stop"],r["elapsed_s"],"retained" if reuse else "new",flush=True)
if __name__=="__main__":
    if sys.argv[1]=="lock":design()
    else:main(sys.argv[1])
