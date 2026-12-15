"""Time a single-user, streamed Qwen4 chat locally using exactly 128 Ki input tokens."""
import argparse
import gzip
import hashlib
import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

URL = "http://127.0.0.1:8097"
TARGET = 131072
SEED = 84751
SYSTEM = "You are an editor of fictional municipal records. Read the supplied text carefully and answer in English. Use only the information in the request."
ANSWERS = ("EMBER-714", "TULIP-528", "KITE-963")
QUESTION = ("Report the signed clearance codes for Copper Quay, Linden Ridge, and Hawthorn Pier in that order. "
            "Then write a 160-word handover note explaining which service each site cleared and why the signed entries matter. "
            "Use plain English.\nEnd of request.")


def tokenize(session, text):
    result = session.post(URL + "/tokenize", json={"content": text, "add_special": False}, timeout=120)
    result.raise_for_status()
    return result.json()["tokens"]


def detokenize(session, ids):
    result = session.post(URL + "/detokenize", json={"tokens": ids}, timeout=120)
    result.raise_for_status()
    return result.json()["content"]


def documents():
    rng = random.Random(SEED)
    sites = ["Willow Road", "Northbank", "Far Mill", "West Garden", "Cedar Hall", "Eastgate", "Marsh Lane", "Beacon Hill", "Reed Wharf", "Woodbine", "Grove Station"]
    services = ["drainage inspection", "street lighting", "bridge survey", "path repairs", "shelter maintenance", "water meter", "roof inspection", "bus timetable", "traffic signals"]
    notes = ["the night crew requested new readings", "the first map used the old street name", "the contractor sent a revised photograph",
             "the next inspection falls after the holiday", "two measurements differed", "the dispatcher had moved the booking",
             "the printed plan omitted an entrance", "the maintenance team confirmed the dimensions", "the council needed a second estimate"]
    actions = ["recheck the west entrance", "approve the amended plan", "book a follow-up inspection", "replace the temporary sign",
               "request the original invoice", "notify residents", "compare the two survey maps", "verify the depot inventory"]
    forms = [
        "Entry {n}. At {s}, the {a} record was amended on day {d} because {q}. The supervisor asked staff to {v}.",
        "On day {d}, the office received file {n} from {s}. Its subject was {a}. The reviewer suggested staff {v} after learning that {q}.",
        "File {n} concerns {a} at {s}. Day {d} correspondence records that {q}. The agreed next action was to {v}.",
        "{s} logged a {a} enquiry on day {d} under reference {n}. Since {q}, the duty officer made a note to {v}.",
    ]
    rows = []
    for idx in range(4400):
        rows.append(rng.choice(forms).format(n=idx+1, s=rng.choice(sites), a=rng.choice(services),
                    d=rng.randint(1, 365), q=rng.choice(notes), v=rng.choice(actions)))
    return "\n".join(rows)


def make_full_prompt(session, overhead, target):
    ids = tokenize(session, documents())
    if len(ids) < target:
        raise RuntimeError(f"Source document has only {len(ids)} tokens")
    marks = ["Signed clearance for Copper Quay: the drainage inspection was cleared under code EMBER-714.",
             "Signed clearance for Linden Ridge: the bridge survey was cleared under code TULIP-528.",
             "Signed clearance for Hawthorn Pier: the emergency lighting test was cleared under code KITE-963."]
    budget = target - overhead - 384
    points = [0, round(budget * 0.055), round(budget * 0.505), round(budget * 0.955), budget]
    chunks = [detokenize(session, ids[a:b]) for a,b in zip(points,points[1:])]
    elements = ["Notebook:"]
    for i,chunk in enumerate(chunks):
        elements.append(chunk)
        if i < len(marks):
            elements.append(marks[i])
    dossier = "\n".join(elements)
    def render(pads):
        return dossier + "\nIndex checks:" + " ok"*pads + "\n\n" + QUESTION
    pads = max(0, target - overhead - len(tokenize(session, render(0))))
    for _ in range(5):
        text = render(pads)
        drift = target - overhead - len(tokenize(session, text))
        if drift == 0:
            return text
        pads += drift
        if pads < 0:
            break
    raise RuntimeError("Could not size the prompt to the exact requested token budget")


def query(session, model, messages, limit, label):
    payload = {"model": model, "messages": messages, "max_tokens": limit, "stream": True,
               "stream_options": {"include_usage": True}, "temperature": 0, "seed": SEED,
               "reasoning_effort": "none", "chat_template_kwargs": {"enable_thinking": False}}
    print(f"{label} request started", datetime.now(timezone.utc).isoformat(), flush=True)
    start = time.perf_counter()
    first_text = last_text = first_event = None
    text_parts, reasoning_parts = [], []
    timings, usage, finish = {}, {}, None
    with session.post(URL + "/v1/chat/completions", json=payload, stream=True, timeout=(10, 7200)) as response:
        if not response.ok:
            raise RuntimeError(f"HTTP {response.status_code}: {response.text[:1000]}")
        for line in response.iter_lines(chunk_size=128):
            if not line.startswith(b"data:"):
                continue
            data = line[5:].strip()
            if data == b"[DONE]":
                break
            packet = json.loads(data)
            if "error" in packet:
                raise RuntimeError(str(packet["error"]))
            timings.update(packet.get("timings") or {})
            usage.update(packet.get("usage") or {})
            for choice in packet.get("choices", []):
                delta = choice.get("delta", {})
                reasoning = delta.get("reasoning_content") or ""
                answer = delta.get("content") or ""
                now = time.perf_counter()
                if first_event is None and (answer.strip() or reasoning.strip()):
                    first_event = now
                if reasoning:
                    reasoning_parts.append(reasoning)
                if answer:
                    if first_text is None and answer.strip():
                        first_text = now
                        print(f"{label} first visible answer in {now-start:.2f}s", flush=True)
                    text_parts.append(answer)
                    last_text = now
                finish = choice.get("finish_reason") or finish
    end = time.perf_counter()
    if first_text is None:
        raise RuntimeError(f"No visible answer in {label}: reasoning={''.join(reasoning_parts)[:250]!r}")
    tokens = usage.get("completion_tokens", timings.get("predicted_n"))
    observed = (tokens-1)/(last_text-first_text) if tokens and tokens>1 and last_text>first_text else None
    result = {"label":label,"time_to_first_visible_seconds":round(first_text-start,4),
              "time_to_first_generated_seconds":round(first_event-start,4),"total_wall_seconds":round(end-start,4),
              "wall_decode_tokens_per_second":round(observed,3) if observed else None,
              "usage":usage,"timings":timings,"finish_reason":finish,"answer":"".join(text_parts)}
    print(label, json.dumps({k:v for k,v in result.items() if k!="answer"}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target",type=int,default=TARGET)
    parser.add_argument("--output",type=Path,default=Path(__file__).with_name("benchmark-results.json"))
    parser.add_argument("--prepared-prompt",type=Path,help="Use a previously sized copy of the synthetic dossier without sending a warm-up request.")
    args=parser.parse_args()
    session=requests.Session()
    session.trust_env=False
    response=session.get(URL+"/v1/models",timeout=20)
    response.raise_for_status()
    model=response.json()["data"][0]["id"]
    results={"utc_start":datetime.now(timezone.utc).isoformat(),"model":model,"target_input_tokens":args.target,
             "seed":SEED,"temperature":0,"reasoning":"off","max_output_tokens":160,"runs":[]}
    def save():
        tmp=args.output.with_name(args.output.name+".tmp")
        tmp.write_text(json.dumps(results,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        tmp.replace(args.output)
    def messages(prompt):
        return [{"role":"system","content":SYSTEM},{"role":"user","content":prompt}]
    prepared=args.prepared_prompt
    if prepared is None and args.target==TARGET:
        bundled=Path(__file__).with_name("benchmark-input-128k.txt.gz")
        if bundled.exists():
            prepared=bundled
    if prepared is not None:
        data=prepared.read_bytes()
        prompt=(gzip.decompress(data) if prepared.suffix==".gz" else data).decode("utf-8")
    else:
        short="Notebook:\nOn Monday a clerk logged 12 packages. On Tuesday she logged 18. Give the total, then explain the arithmetic in one sentence.\nEnd of request."
        warmup=query(session,model,messages(short),48,"short")
        results["runs"].append(warmup);save()
        overhead=warmup["usage"]["prompt_tokens"]-len(tokenize(session,short))
        results["chat_template_overhead_tokens"]=overhead
        prompt=make_full_prompt(session,overhead,args.target)
    results["prompt_sha256"]=hashlib.sha256(prompt.encode()).hexdigest()
    clear=session.post(URL+"/slots/0?action=erase",json={},timeout=25)
    results["erase_response"]={"status":clear.status_code,"body":clear.text[:250]}
    save()
    cmds=messages(prompt)
    long=query(session,model,cmds,160,"fresh_long")
    long["expected_codes"]=list(ANSWERS)
    long["codes_recalled"]=[a for a in ANSWERS if a in long["answer"]]
    results["runs"].append(long);save()
    count=long["usage"].get("prompt_tokens")
    if count!=args.target:
        raise RuntimeError(f"Server actually counted {count}, expected {args.target}")
    follow=cmds+[{"role":"assistant","content":long["answer"]},{"role":"user","content":"Answer in one sentence. What was the code for the bridge survey, and which site signed it?"}]
    again=query(session,model,follow,50,"follow_up")
    results["runs"].append(again);save()

if __name__=="__main__":
    main()
