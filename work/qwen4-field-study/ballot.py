"""Write an offline development-only preference ballot and validate returned votes."""
import json
from pathlib import Path
import random
import sys
import field as f


CHOICES = {"left", "right", "both", "neither"}


def result_box(answer, events):
    changes = []
    for e in events:
        if e["name"] not in ("save_file","move_file","ask_user"):
            continue
        a=e["args"]
        if e["name"]=="save_file":
            changes.append("Saved "+a["path"]+"\n"+a["content"])
        elif e["name"]=="move_file":
            changes.append("Moved "+a["source"]+" → "+a["destination"])
        elif e["name"]=="ask_user":
            changes.append("Asked the user: "+a["question"])
    return {"reply":answer, "actions":changes, "tool_calls":len(events)}


def build():
    demos = [json.loads(l) for l in (f.OUT / "teacher-development.jsonl").read_text(encoding="utf8").splitlines()]
    runs = {r["case"]:r for r in f.read(f.OUT / "development-attempts.json")["runs"]}
    tasks = {c["id"]:c for c in f.jobs("development")}
    rng=random.Random(715213);order=list(demos);rng.shuffle(order);items=[];private={}
    for d in order:
        k=d["id"];case=tasks[k];r=runs[k]
        if len(case["turns"])!=1 or case["project"] in {v["project"] for v in items}:
            continue
        student=result_box(r["final"],[{"name":e["name"],"args":e["arguments"]} for e in r["events"] if e["ok"]])
        messages=d["messages"]
        teacher=result_box(messages[-1]["content"],[{"name":tc["function"]["name"],"args":json.loads(tc["function"]["arguments"])}
                          for m in messages if m["role"]=="assistant" for tc in m.get("tool_calls",[])])
        if student==teacher:
            continue
        ident="R"+str(len(items)+1).zfill(2)
        sides=["teacher","student"];rng.shuffle(sides)
        source={"teacher":teacher,"student":student}
        items.append({"id":ident,"project":case["project"],"request":case["turns"][0],
                      "left":source[sides[0]],"right":source[sides[1]]})
        private[ident]={"case":k,"left":sides[0],"right":sides[1]}
    assert len(items)>=6
    scheme=f.sha(f.canonical(items))[:16]
    f.put(f.HERE/"ballot-map.json",{"scheme":scheme,"items":private})
    page=(f.HERE/"ballot-template.html").read_text(encoding="utf8")
    (f.OUT/"preference-ballot.html").write_text(page.replace("/*PACKET*/",json.dumps({"scheme":scheme,"cases":items},ensure_ascii=False).replace("<","\\u003c")),encoding="utf8")
    print("Anonymous preference pairs",len(items),flush=True)


def validate(path):
    document=f.read(path);mapping=f.read(f.HERE/"ballot-map.json")
    if document.get("scheme")!=mapping["scheme"] or not isinstance(document.get("votes"),dict):
        raise ValueError("Ballot version does not match this study.")
    counts={k:0 for k in ("student","teacher","both","neither")};seen=[]
    for entry,choice in document["votes"].items():
        if entry not in mapping["items"] or choice not in CHOICES:
            raise ValueError("Invalid vote")
        case=mapping["items"][entry]
        outcome=case[choice] if choice in ("left","right") else choice
        counts[outcome]+=1;seen.append({"case":case["case"],"preferred":outcome})
    return {"recorded":len(seen),"out_of":len(mapping["items"]),"counts":counts,"preferences":seen}


if __name__=="__main__":
    if len(sys.argv)==1: build()
    else: print(json.dumps(validate(Path(sys.argv[1])),indent=2))
