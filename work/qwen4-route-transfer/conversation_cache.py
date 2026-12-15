"""Measure true appended chat turns versus the previously measured rewritten user message."""
import argparse
import json
from pathlib import Path
import random
import statistics as stats
import study as st
import long_trial
import scoring
from run_long import tok

def lock():
    dst=st.OUT/"conversation-cache-design.json"
    if dst.exists():raise FileExistsError(dst)
    assert (st.OUT/"long-results.json").exists()
    st.put(dst,{"utc":st.now(),"code":st.filehash(Path(__file__)),
      "trigger":"The three repeated-document probes that rewrote the previous user message reported zero cached tokens despite a long shared text prefix. Test canonical conversation structure separately.",
      "method":"Three fresh ~8K examples append an actual previous assistant answer and a new user turn, exactly preserving the old messages. Send byte-identical full follow-up histories after a reset and after priming. Alternate order and record whether the prior answer also matched on a repeated prime. Count the prime cost. Measure cached tokens, first visible output and accuracy.",
      "long_gate":"If median warm cache fraction is >=0.80, at least two cold and warm answers name the intended tag, and the histories matched, run one additional >=128K-token prior-turn example. It is a cache-latency probe, not a long-reasoning test. If the small gate fails, withhold a long-cache speedup claim."})

def one(client,i,n):
    rng=random.Random(18017+i);codes=("VELUM","TEAK","CLOVE","COBALT");code=codes[i]
    lines=[];count=0;j=0
    while count<n+200:
        j+=1;s=long_trial.noise(rng,j);lines.append(s);count+=len(tok.encode_ordinary(s+"\n"))
    doc=tok.decode(tok.encode_ordinary("\n".join(lines))[:n])
    prefix=[{"role":"system","content":"Read the supplied document. Answer the question in one word."},
            {"role":"user","content":doc+"\nFile stamp "+code+". Desk code JUNO. Which desk code is recorded? One word."}]
    question={"role":"user","content":"What file stamp was recorded in the same document? One word."}
    client.reset();prime,m=client.chat(prefix,[],False,32,650)
    transcript=[*prefix,prime,question];prime_metrics=[m];out={}
    if i%2==0 or n>100000:order=("warm","cold")
    else:order=("cold","warm")
    same=True
    for mode in order:
        if mode=="cold":client.reset()
        elif order[0]=="cold":
            client.reset();prime2,m2=client.chat(prefix,[],False,32,650)
            prime_metrics.append(m2);same=prime2==prime
        ans,data=client.chat(transcript,[],False,32,650)
        # Both requests receive the exact same bytes; the human-visible result is also checked.
        text=scoring.norm(scoring.scalar_text(ans.get("content") or "")).rstrip(".")
        out[mode]={"answer":ans.get("content"),"exact":text==code.lower(),"metrics":data}
    return {"pair":i,"document_tokens":len(tok.encode_ordinary(doc)),"expected":code,"same_prior_assistant_reply":same,
            "identical_followup_transcript_sha256":st.agent.digest(st.agent.canonical(transcript)),
            "prime":prime_metrics,"prime_answer":prime["content"],"conditions":out}

def run():
    assert st.get(st.OUT/"conversation-cache-design.json")["code"]==st.filehash(Path(__file__))
    rows=[]
    with st.laboratory("append-cache") as c:
        for i in range(3):
            rows.append(one(c,i,8060));st.put(st.HERE/"prefix-pairs"/f"{i}.json",rows[-1])
            print("Appended cache",i,rows[-1]["conditions"]["warm"]["metrics"]["usage"],flush=True)
        def share(row):
            u=row["conditions"]["warm"]["metrics"]["usage"];return u.get("prompt_tokens_details",{}).get("cached_tokens",0)/u["prompt_tokens"]
        eligible=stats.median(share(r) for r in rows)>=.8 and sum(all(z["exact"] for z in r["conditions"].values()) for r in rows)>=2 and all(r["same_prior_assistant_reply"] for r in rows)
        if eligible:
            rows.append(one(c,3,131072));st.put(st.HERE/"prefix-pairs/long.json",rows[-1])
    st.put(st.OUT/"conversation-cache-results.json",{"utc":st.now(),"long_gate":eligible,"pairs":rows})

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("action",choices=("lock","run"));op=p.parse_args().action
    lock() if op=="lock" else run()
