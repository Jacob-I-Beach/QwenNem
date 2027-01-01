"""Optional handoff pilot on a user-started loopback chat server with native tools.

Default is the offline scratch-file check. No command or path from the model
is ever executed. Only the host may create the generated temporary artifact.
"""
from pathlib import Path
import argparse
import json
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[2]/"scripts")]
import handoff
import recovery


def exercise(model,profile,order,send,report,max_tokens=192):
    rows=[]
    for family,state,form in handoff.sequence(order):
        calls=[]
        def solve(packet):
            packet["model"]=model
            packet["max_tokens"]=max_tokens
            if profile=="standard":
                for key in ["seed","reasoning_effort","chat_template_kwargs"]:
                    packet.pop(key)
            elif profile=="llama":
                packet["reasoning_effort"]="off"
            elif profile!="strata":
                raise ValueError("Invalid tool profile")
            start=time.monotonic()
            reply=send(packet,"handoff")
            elapsed_ms=round((time.monotonic()-start)*1000)
            if len(reply.get("choices",[]))!=1:
                raise ValueError("Expected one response")
            answer=handoff.parse(reply)
            choice=reply["choices"][0]
            message=choice.get("message",{})
            usage=reply.get("usage") or {}
            finish=choice.get("finish_reason")
            calls.append(dict(hash=handoff.digest(packet),operation=answer,wall_ms=elapsed_ms,
                              finish=finish if finish in ("stop","tool_calls","length") else "other",
                              count=len(message.get("tool_calls") or []),
                              text=bool((message.get("content")or "").strip()),
                              prompt=usage.get("prompt_tokens"),output=usage.get("completion_tokens")))
            return answer
        result=handoff.trial(family,state,form,solve)
        rows.append(dict(**result,calls=calls))
        report(len(rows),family,state,form,result["passed"])
    return rows


def summarize(rows):
    counts={}
    for form in ("memo","record"):
        group=[r for r in rows if r["form"]==form]
        counts[form]=dict(tasks=len(group),first=sum(r["first"]for r in group),
                          passed=sum(r["passed"]for r in group),blocked=sum(r["blocked"]for r in group),
                          created=sum(r["writes"]for r in group),
                          requests=sum(len(r["calls"])for r in group),
                          model_ms=sum(c["wall_ms"]for r in group for c in r["calls"]))
    return counts


def offline():
    handoff.self_test()
    # A server returning prose for every operation should never touch the target.
    def reply(packet, label):
        return {"choices":[{"finish_reason":"stop","message":{"content":"Created successfully."}}]}
    rows=exercise("example","standard","daily",reply,lambda *args:None)
    assert len(rows)==60 and all(not r["writes"] and r["protected"] and not r["passed"] for r in rows)
    assert summarize(rows)["record"]["passed"]==0
    print("Prose-only false completion rejected. No server contacted.")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--port",type=int)
    cli.add_argument("--max-tokens",type=int,default=192,help="Per decision, 1 to 4096")
    cli.add_argument("--model",help="Local model ID, retained in the result")
    cli.add_argument("--profile",choices=["standard","strata","llama"],default="standard")
    cli.add_argument("--reverse",action="store_true",help="Reverse the order and alternate the first format")
    cli.add_argument("--out",type=Path)
    args=cli.parse_args()
    if not __debug__:
        cli.error("Run without Python optimization")
    if args.port is None and args.out is None and args.model is None:
        offline()
        return
    if not args.port or not args.model or not args.out or args.out.exists() or not args.out.parent.is_dir():
        cli.error("Choose a local --port, --model and a new --out file")
    order="tail" if args.reverse else "daily"
    if not 1 <= args.max_tokens <= 4096:
        cli.error("Choose 1 to 4096 output tokens")
    records=exercise(args.model,args.profile,order,recovery.local(args.port),print,args.max_tokens)
    results=dict(model=args.model,profile=args.profile,max_tokens=args.max_tokens,reverse=args.reverse,records=records,summary=summarize(records))
    with args.out.open("x",encoding="utf-8") as stream:
        json.dump(results,stream,indent=2)
    print(json.dumps(results["summary"],indent=2))


if __name__=="__main__":
    main()
