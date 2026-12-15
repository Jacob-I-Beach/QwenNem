"""Acquire bounded public development slices after the local transfer experiment."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import io
import json
from pathlib import Path
import re
import tarfile
from urllib.parse import urlencode
import requests
import study as st

DATA=st.HERE/"public-slices"
HUB="https://datasets-server.huggingface.co"
CANDIDATES={"when":"nvidia/When2Call","qasper":"allenai/qasper","swe":"SWE-Gym/SWE-Gym"}

def session():
    s=requests.Session();s.trust_env=False;s.headers["User-Agent"]="Local-Qwen-Research/1.0";return s

def bounded(url,limit,params=None,prefix=False):
    with session() as s,s.get(url,params=params,timeout=(8,35),stream=True) as r:
        r.raise_for_status();buf=bytearray()
        for content in r.iter_content(32768):
            if len(buf)+len(content)>limit:
                if not prefix:raise ValueError("source exceeded size bound")
                buf.extend(content[:limit-len(buf)]);break
            buf.extend(content)
        return bytes(buf),r.url

def snapshot(key,rows,sources):
    p=DATA/(key+".json")
    st.put(p,rows)
    return {"source":key,"records_in_local_slice":len(rows),"rows_sha256":st.filehash(p),"sources":sources}

def hubrows(repo,config,count,offset=0):
    raw,url=bounded(HUB+"/rows",6_500_000,{"dataset":repo,"config":config,"split":"train","offset":offset,"length":count})
    response=json.loads(raw)
    rows=[r["row"] for r in response["rows"] if not r.get("truncated_cells")]
    return rows,{"url":url,"response_sha256":st.agent.digest(raw),"returned":len(response["rows"]),"complete_rows":len(rows)}

def when():
    repo=CANDIDATES["when"];records=[];sources=[]
    for offset in (0,500,4000,8000):
        rr,meta=hubrows(repo,"train_sft",12,offset);records+=rr;sources.append(meta)
    return snapshot("when",records,sources)

def tat():
    for branch in ("master","main"):
        try:
            raw,url=bounded("https://raw.githubusercontent.com/NExTplusplus/TAT-QA/"+branch+"/dataset_raw/tatqa_dataset_train.json",480000,prefix=True)
            break
        except requests.HTTPError:
            if branch=="main":raise
    text=raw.decode("utf8",errors="ignore");start=text.find("[")+1;records=[];decoder=json.JSONDecoder()
    while start<len(text) and len(records)<24:
        while start<len(text) and text[start] in ", \t\r\n":start+=1
        try:obj,stop=decoder.raw_decode(text,start)
        except ValueError:break
        records.append(obj);start=stop
    assert len(records)>=4 and all("table" in r and "questions" in r for r in records)
    return snapshot("tat",records,[{"url":url,"bounded_prefix_bytes":len(raw),"prefix_sha256":st.agent.digest(raw)}])

def qasper():
    repo=CANDIDATES["qasper"]
    try:
        split,url=bounded(HUB+"/splits",250000,{"dataset":repo})
        cfg=next(r["config"] for r in json.loads(split)["splits"] if r["split"]=="train")
        records=[];sources=[]
        for offset in (0,80,140):
            rr,m=hubrows(repo,cfg,6,offset);records+=rr;sources.append(m)
        if len(records)>=6:return snapshot("qasper",records,sources)
    except (ValueError,KeyError,StopIteration,requests.RequestException):
        pass
    raw,url=bounded("https://qasper-dataset.s3.us-west-2.amazonaws.com/qasper-train-dev-v0.3.tgz",28_000_000)
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:gz") as t:
        member=next(m for m in t.getmembers() if "train" in Path(m.name).name and m.name.endswith(".json") and m.isfile())
        if member.size>100_000_000:raise ValueError("Unexpected source size")
        data=json.load(t.extractfile(member))
    return snapshot("qasper",[dict(v,id=i) for i,v in list(data.items())[:40]],[{"url":url,"archive_sha256":st.agent.digest(raw),"member":member.name,"selected":"first 40 training papers"}])

def swe():
    records=[];sources=[]
    for offset in (0,750):
        rr,m=hubrows(CANDIDATES["swe"],"default",6,offset);sources.append(m)
        for r in rr:
            if re.search(r"\b(exploit|security|vulnerability|CV[E]|payload|malware|virus|attack|weapon)\b",r.get("problem_statement","")+" "+str(r.get("instance_id","")),re.I):continue
            records.append(r)
    return snapshot("swe",records,sources)

def run():
    assert (st.OUT/"primary-diagnosis.json").is_file() and (st.OUT/"long-results.json").is_file()
    DATA.mkdir(exist_ok=True)
    intake={}
    with ThreadPoolExecutor(max_workers=4) as pool:
        tasks={k:pool.submit(f) for k,f in (("when",when),("tat",tat),("qasper",qasper),("swe",swe))}
        for k,work in tasks.items():
            try:intake[k]=work.result()
            except Exception as e:intake[k]={"source":k,"error":str(e)[:350]}
    st.put(st.OUT/"source-intake.json",{"utc":st.now(),"intake":intake,"local_inference_only":True,
           "scope":"Public source requests only. Raw excerpts reside in the research workspace. No user material was uploaded. A source slice is not a new training run or evidence of an improvement."})
    print([(k,v.get("records_in_local_slice",v.get("error"))) for k,v in intake.items()],flush=True)

if __name__=="__main__":run()
