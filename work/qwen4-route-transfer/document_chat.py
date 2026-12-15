"""Ask follow-up questions about one stable local document."""
import argparse
import json
from pathlib import Path
import sys
from urllib.request import build_opener,ProxyHandler
from app_cli import LocalResponseOnly
from local_client import LocalClient

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document",type=Path)
    parser.add_argument("--ask",action="append",help="Ask this question; repeat the option to run a continuous conversation")
    parser.add_argument("--server",default="http://127.0.0.1:8097")
    parser.add_argument("--max-output",type=int,default=384)
    args=parser.parse_args()
    if not 8<=args.max_output<=1500:parser.error("Use an output budget between 8 and 1,500 tokens.")
    if args.document.stat().st_size>2_000_000:parser.error("This example supports text files up to 2 MB. Token limits also apply.")
    body=args.document.read_text(encoding="utf-8-sig");client=LocalClient(args.server)
    client.client=build_opener(ProxyHandler({}),LocalResponseOnly())
    history=[{"role":"system","content":"Read the supplied reference. Answer the user using the evidence and requested format."}]
    def send(question):
        content=body+"\n\n"+question if len(history)==1 else question
        history.append({"role":"user","content":content})
        try:reply,stats=client.chat(history,[],False,args.max_output,700)
        except (RuntimeError,OSError,TimeoutError) as err:
            history.pop();raise SystemExit("Local document request failed: "+str(err))
        history.append(reply)
        print(reply.get("content") or "(No visible reply)",flush=True)
        u=stats["usage"]
        print(json.dumps({"turn":(len(history)-1)//2,"input_tokens":u["prompt_tokens"],
          "cached_tokens":u.get("prompt_tokens_details",{}).get("cached_tokens",0),
          "first_text_seconds":stats["first_s"],"wall_seconds":round(stats["wall_s"],3),"finish":stats["finish"]}),file=sys.stderr,flush=True)
    if args.ask:
        for q in args.ask:send(q)
    else:
        if not sys.stdin.isatty():parser.error("Supply --ask in non-interactive mode.")
        print("Enter a question. A blank line ends this local session.",file=sys.stderr)
        while (q:=input("> ").strip()):send(q)

if __name__=="__main__":main()
