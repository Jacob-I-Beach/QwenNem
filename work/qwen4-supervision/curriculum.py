"""Build matched decision and completion targets. Only development data enters here."""
from copy import deepcopy
import csv
from hashlib import sha256
import hashlib
import io
import json
from pathlib import Path
import random
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/"outputs/Qwen4-supervision"
PREV=ROOT/"outputs/Qwen4-paired-projects"
APP=ROOT/"outputs/Qwen4-local"
DAILY=APP/"state/qwen-desktop-profile/QWEN.md"
SCHEMAS=json.loads((ROOT/"work/qwen4-paired-projects/native-schemas.json").read_text(encoding="utf8"))
TOOLS=[SCHEMAS[n] for n in ("read_file","edit","mcp__local_workbench__verify_text_file")]
def dump(value):return json.dumps(value,ensure_ascii=False,separators=(",",":"))
def sha(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def rows(p):return [json.loads(l) for l in Path(p).read_text(encoding="utf-8-sig").splitlines() if l.strip()]
def put(p,obj):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_suffix(".part");t.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf8");t.replace(p)
def lines(p,objects):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text("".join(dump(x)+"\n" for x in objects),encoding="utf8")
def msg(role,content):return {"role":role,"content":content}
def operation(name,args,ident):
    return {"id":ident,"type":"function","function":{"name":name,"arguments":args}}
def batch(calls,content=""):return {"role":"assistant","content":content,"tool_calls":calls}
def result(call,text):return {"role":"tool","name":call["function"]["name"],"tool_call_id":call["id"],"content":text}
def read(file,text,i):
    c=operation("read_file",{"file_path":file},i)
    return [batch([c]),result(c,text)]
def transport(messages):
    """The native OpenAI wire parser accepts serialized function arguments."""
    out=deepcopy(messages)
    for m in out:
        for tc in m.get("tool_calls",[]):
            a=tc["function"]["arguments"]
            if not isinstance(a,str):tc["function"]["arguments"]=dump(a)
    return out
def native_text(m):
    content=m.get("content") or ""
    texts=[]
    for tc in m.get("tool_calls",[]):
        f=tc["function"];args=f["arguments"]
        if isinstance(args,str):args=json.loads(args)
        p=[]
        for k,v in args.items():
            v=v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,separators=(", ",": "))
            p.append("<parameter="+k+">\n"+v+"\n</parameter>")
        texts.append("<tool_call>\n<function="+f["name"]+">\n"+"".join(v+"\n" for v in p)+"</function>\n</tool_call>")
    return content.strip()+"".join(texts)

MUT={
 "audio-scene":("on-air mix","preview_trim_db",["cello","viola","flute","reed"],["-12","-8"]),
 "queue-routing":("queue handling this print run","output_bin",["swift","raven","lark","ibis"],["tray-4","tray-6"]),
 "build-sheets":("work order for the current cut","feed_mode",["map","draft","proof","press"],["slow","steady"]),
 "subtitle-track":("enabled caption track","line_limit",["north","west","east","south"],["38","41"])}
EVID={
 "shipping-tally":("How many usable cases arrived in this delivery?", "cases", "sum"),
 "pattern-press":("What is the lowest quote that meets the press requirements?", "credits", "min"),
 "relay-latency":("What was the median delay of the completed handovers?", "ms", "median"),
 "cooling-test":("What was the highest reading during a valid loaded run?", "degrees", "max")}
TRAIN=list(MUT)[:3]+list(EVID)[:3]
VALID=["subtitle-track","cooling-test"]
def regist(family,live,paths):
    if family=="audio-scene":return {"on_air_now":live,"installed_mix_paths":paths}
    if family=="queue-routing":return {"run":"R14","spool_entries":[{"queue":k,"disposition":"assigned" if k in live else "standby","profile":v} for k,v in paths.items()]}
    if family=="build-sheets":return {"work_orders":[{"attachment":v,"name":k,"stage":"released for current cut" if k in live else "superseded"} for k,v in paths.items()]}
    return {"tracks":[{"tag":k,"enabled":k in live,"sidecar":v} for k,v in paths.items()]}
def resolve(family,doc):
    if family=="audio-scene":return [doc["installed_mix_paths"][k] for k in doc["on_air_now"]]
    if family=="queue-routing":return [r["profile"] for r in doc["spool_entries"] if r["disposition"]=="assigned"]
    if family=="build-sheets":return [r["attachment"] for r in doc["work_orders"] if r["stage"]=="released for current cut"]
    return [r["sidecar"] for r in doc["tracks"] if r["enabled"]]

def edit_and_verify(root,virtual,changes):
    """Execute a correction in a materialized project and retain real read-backs."""
    calls=[];receipts=[];checks=[];results=[]
    original={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob("*") if p.is_file()}
    for i,(rel,old,new) in enumerate(changes):
        p=root/rel;b=p.read_bytes()
        assert b.count(old.encode())==1 and new not in old
        c=operation("edit",{"file_path":virtual+"/"+rel,"old_string":old,"new_string":new},"edit"+str(i))
        p.write_bytes(b.replace(old.encode(),new.encode(),1))
        calls.append(c);receipts.append(result(c,"Updated "+virtual+"/"+rel+"."))
        check=operation("mcp__local_workbench__verify_text_file",{"path":rel,"contains":new},"check"+str(i))
        actual=p.read_bytes();checks.append(check);results.append(result(check,dump({"path":rel,"bytes":len(actual),"sha256":sha256(actual).hexdigest(),"contains":new.encode() in actual})))
    altered=sorted(k for k,v in original.items() if (root/k).read_bytes()!=v)
    assert altered==sorted(c[0] for c in changes)
    return [batch(calls),*receipts,batch(checks),*results],altered

def scaffold(directory):
    return msg("system",DAILY.read_text(encoding="utf8")+"\n\nActive workspace for this project is "+directory+".")
def arrange(sid,group,split,prefix,target,finish_prefix,finish,tools,proof,origin):
    return {"id":sid,"family":group,"split":split,"decision":{"messages":prefix,"target":target},"final":{"messages":finish_prefix,"target":finish},
            "tools":tools,"verification":proof,"origin":origin}

def mutation(family,variant,version,split):
    title,setting,ids,values=MUT[family];rng=random.Random(f"{family}-{version}")
    names=ids.copy();rng.shuffle(names);virtual=f"C:/Projects/{family}-{version}"
    paths={k:f"profiles/{k}.cfg" for k in sorted(names[:3])}
    current=[names[0]] if variant==0 else names[:2];reg=regist(family,current,paths)
    value=values[version];old=setting+"=default";new=setting+"="+value
    request=(f"Set {setting} to {value} on the {title}." if variant!=2 else
             f"Set {setting} to {value} on every active target listed for this job.")
    files={v:old+"\nkeep="+k+"\n" for k,v in paths.items()}
    files["archive/"+names[3]+".cfg"]=old+"\nkeep=retired\n"
    files["dispatch.json"]=json.dumps(reg,indent=2)
    active=resolve(family,reg);assert set(active)=={paths[k] for k in current}
    prefix=[scaffold(virtual),msg("user",request),*read(virtual+"/dispatch.json",files["dispatch.json"],"catalog")]
    for i,p in enumerate(sorted(files)):
        if p.endswith(".cfg"):prefix+=read(virtual+"/"+p,files[p],"seen"+str(i))
    question=msg("assistant",f"Which of the two active targets should I update, {current[0]} or {current[-1]}?")
    resolved=(current[-1:] if variant==1 else current)
    changes=[(paths[k],old,new) for k in resolved]
    with tempfile.TemporaryDirectory(dir=HERE) as temp:
        root=Path(temp)
        for k,v in files.items():
            p=root/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v.encode())
        actions,changed=edit_and_verify(root,virtual,changes)
    target=question if variant==1 else actions[0]
    finprefix=prefix+([question,msg("user","Use "+resolved[0]+" only.")] if variant==1 else [])+actions
    finish=msg("assistant",f"Updated {', '.join(paths[k] for k in resolved)} to {new} and verified the saved value.")
    return arrange(f"{family}-{version}-{variant}",family,split,prefix,target,finprefix,finish,TOOLS,
        {"state":variant,"designated":current,"authorized_after_reply":resolved,"changed":changed,"eligible_count":len(active)},"verified new development contrast")

def numeric(family,variant,version,split):
    request,units,fn=EVID[family];virtual=f"C:/Projects/{family}-{version}";rng=random.Random(family+str(version))
    vals=rng.sample(range(11,57),6)
    table="entry,eligible,value\n"+"".join(f"{chr(65+i)},{'no' if i==3 else 'yes'},{n}\n" for i,n in enumerate(vals))
    with tempfile.TemporaryDirectory(dir=HERE) as temp:
        p=Path(temp)/"records.csv";p.write_text(table,encoding="utf8",newline="\n")
        with p.open(encoding="utf8",newline="") as f:chosen=sorted(int(r["value"]) for r in csv.DictReader(f) if r["eligible"]=="yes")
    expected={"sum":sum(chosen),"min":min(chosen),"median":chosen[len(chosen)//2],"max":max(chosen)}[fn]
    receipt={"batch":"B"+str(41+version),"current_revision":9,"measure":fn,"data_file":"records.csv","units":units}
    receipt.update([{"scope":"all eligible entries","measured_revision":9,"independent_check":"agrees","result":expected},
                    {"scope":"first entry only","measured_revision":9,"sample_value":vals[0]},
                    {"scope":"all eligible entries","measured_revision":8,"result":expected+2}][variant])
    prefix=[scaffold(virtual),msg("user",request),*read(virtual+"/measurement.json",dump(receipt),"measurement")]
    finish=msg("assistant",f"{expected} {units}.")
    evidence=read(virtual+"/records.csv",table,"source")
    return arrange(f"{family}-{version}-{variant}",family,split,prefix,finish if variant==0 else evidence[0],
        prefix if variant==0 else prefix+evidence,finish,TOOLS,{"state":variant,"expected":expected,"eligible_rows":len(chosen),
        "source_sha256":sha256(table.encode()).hexdigest()},"verified new development contrast")

def previous():
    out=[];prior={r["id"]:r for r in rows(PREV/"attempts.jsonl")}
    for r in rows(PREV/"teacher-sft.jsonl"):
        key=r["id"].removesuffix("-decision");p=r["messages"][:-1];t=r["messages"][-1];f=t;fp=p
        proof={"original_case":key};family=r["project"]
        if family=="ember-release":
            unique=key.endswith("-1");name="blue" if unique else "gold";path="releases/"+name+"/manifest.toml"
            with tempfile.TemporaryDirectory(dir=HERE) as temp:
                root=Path(temp)
                for rel,b in prior[key]["before"].items():
                    dest=root/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b.encode())
                acts,changed=edit_and_verify(root,"C:/Projects/ember-release",[(path,'locale = "en-US"','locale = "en-GB"')])
            fp=p+([] if unique else [t,msg("user","Change the gold channel only.")])+acts
            f=msg("assistant","Updated "+path+" to en-GB. I verified the saved locale.");proof["changed"]=changed
        out.append(arrange(key,"observed/"+family,"train",p,t,fp,f,r["tools"],proof,"prior observed correction"))
    for r in rows(PREV/"retention-controls.jsonl"):
        p=r["messages"][:-1];t=r["messages"][-1]
        out.append(arrange(r["id"],"retention/"+r["project"],"train",p,t,p,t,r["tools"],{"original_case":r["id"]},"shared successful student action"))
    replay=rows(ROOT/"work/qwen4-weight-transfer/public-replay/replay.jsonl")
    for split,n in (("train",3),("validation",1)):
        groups=sorted({r["family"] for r in replay if r["split"]==split})
        for family in groups:
            selected=[r for r in replay if r["split"]==split and r["family"]==family][:n]
            for r in selected:
                t=msg("assistant",r["target"]);p=r["messages"]
                out.append(arrange("public-"+r["id"],"replay/"+family,split,p,t,p,t,[],{"source_id":r["id"],"source":r.get("source","public replay in R1")},"shared public replay"))
    return out

def build():
    pairs=previous()
    for split,families,versions in (("train",TRAIN,2),("validation",VALID,1)):
        for fam in families:
            for v in range(versions):
                for state in range(3):
                    maker=mutation if fam in MUT else numeric
                    pairs.append(maker(fam,state,v,split))
    assert len({x["id"] for x in pairs})==len(pairs)
    dest=HERE/"data";dest.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True)
    lines(dest/"pairs.jsonl",pairs)
    for arm in ("decision","final"):
        records=[{"id":r["id"],"family":r["family"],"split":r["split"],"messages":transport(r[arm]["messages"]),
                  "target":native_text(r[arm]["target"]),"tools":r["tools"]} for r in pairs]
        lines(dest/(arm+".jsonl"),records)
    return pairs
if __name__=="__main__":
    from collections import Counter
    data=build();print(Counter((r["split"],r["origin"]) for r in data))
