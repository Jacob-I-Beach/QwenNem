"""Ask the local desktop assistant about the handoff question at the end of a ledger."""
import argparse
import json
from pathlib import Path
import sys
from urllib.request import build_opener,ProxyHandler,Request
from urllib.error import URLError
import evidence_format
import evidence_selector
import verify_archive


def answer(text,mode):
    _,boundary,question=text.rstrip().rpartition("\n\n")
    titles=evidence_selector.QUOTED.findall(question)
    if not boundary or not titles:
        raise ValueError("The final paragraph must contain the handoff request with the collection titles in double quotes.")
    if mode=="records":
        return verify_archive.resolve(text,titles),{"route":"registered CPU ledger interpreter"}
    packet,ids,total=evidence_selector.retrieve(text,question,True)
    messages=[{"role":"system","content":"Use the supplied fictional archive. Answer the requested questions with evidence."},
              {"role":"user","content":packet}]
    payload={"model":"qwen4-local","messages":messages,"temperature":0,"seed":731204,"max_tokens":2304,
             "stream":False,"reasoning_effort":"high","thinking_budget":1000,"chat_template_kwargs":{"enable_thinking":True}}
    req=Request("http://127.0.0.1:8097/v1/chat/completions",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    with build_opener(ProxyHandler({})).open(req,timeout=300) as response:
        result=json.load(response)
    text_reply=result["choices"][0]["message"].get("content") or ""
    obj=evidence_format.render(text_reply,text,titles)
    return obj,{"route":"local Qwen with ID and name retrieval","source_records":total,"selected_records":len(ids),
                "model_input_tokens":result["usage"]["prompt_tokens"]}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("ledger",type=Path)
    parser.add_argument("--mode",choices=("qwen","records"),default="qwen")
    args=parser.parse_args()
    try:
        obj,details=answer(args.ledger.read_text(encoding="utf8"),args.mode)
    except (ValueError,KeyError,URLError) as e:
        parser.exit(2,"The local ledger run could not produce a verified response: "+str(e)+"\n")
    print(json.dumps(obj,ensure_ascii=False,indent=2));print(json.dumps(details,ensure_ascii=False),file=sys.stderr)
