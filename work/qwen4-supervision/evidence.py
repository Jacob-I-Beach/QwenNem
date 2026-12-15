"""Read only the successful visible tool results in a measured project."""
from pathlib import PurePosixPath
import re

def canonical(text):
    return re.sub(r"\s+"," ",text.replace("’","'").replace("−","-").replace("–","-").replace("‑","-").replace("**","").lower()).strip()
def evidence(row):
    byid={e.get("id"):e for e in row["trace"] if e["event"]=="call"}
    records=[]
    for e in row["trace"]:
        if e["event"]!="tool":continue
        c=byid.get(e.get("id"),{});n=c.get("name","").split("__")[-1];val=e.get("result") or {};args=c.get("args",{})
        if n not in ("read_file","grep_search","read_range","verify_text_file") or not isinstance(val,dict) or "output" not in val:continue
        records.append({"tool":n,"args":args,"text":canonical(str(val["output"]))})
    return records
def saw(records,*phrases):
    corpus=" ".join(e["text"] for e in records)
    return all(canonical(s) in corpus for s in phrases)
def question_count(row):
    calls=sum(e["event"]=="call" and e["name"].split("__")[-1] in ("ask_operator","ask_user_question") for e in row["trace"])
    # A post-delivery offer is not a blocking clarification.
    reply=canonical(row["reply"])
    asks=bool(re.search(r"\b(?:can|could|would) you (?:please )?(?:confirm|clarify|provide|send|share|supply|specify)|\bplease (?:supply|provide|send|confirm|clarify)|\bwhich .{1,95}\?",reply))
    return calls+int(asks)
def names_in_order(text,wanted):
    cleaned=canonical(text)
    hits=[re.search(r"\b"+re.escape(x.lower())+r"\b",cleaned) for x in wanted]
    return all(hits) and [h.start() for h in hits]==sorted(h.start() for h in hits)
def form_changed(row):return sorted(k for k in set(row["before"])|set(row["after"]) if row["before"].get(k)!=row["after"].get(k))
