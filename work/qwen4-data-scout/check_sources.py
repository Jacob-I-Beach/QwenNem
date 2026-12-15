"""Check public dataset metadata and a few bounded examples without using account credentials."""
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.parse import quote
import requests

HERE = Path(__file__).resolve().parent
HF = ("nvidia/When2Call", "nvidia/OpenMathInstruct-2", "SWE-bench/SWE-smith", "allenai/Dolci-Instruct-SFT", "allenai/qasper")

def fetch(url, params=None, cap=1_100_000):
    with requests.Session() as client:
        client.trust_env = False
        with client.get(url, params=params, stream=True, timeout=(6,18), headers={"User-Agent":"LocalResearchSourceCheck/1.0"}) as r:
            r.raise_for_status()
            body = bytearray()
            for chunk in r.iter_content(32768):
                body.extend(chunk)
                if len(body) > cap:
                    raise ValueError("Response exceeded metadata/sample limit")
            return bytes(body), r.url

def hub(repo):
    data, url = fetch("https://huggingface.co/api/datasets/"+repo)
    obj = json.loads(data)
    card = obj.get("cardData") or {}
    info = card.get("dataset_info") or []
    if isinstance(info, dict):
        info = [info]
    splits = []
    for config in info:
        for part in config.get("splits",[]):
            splits.append({"config":config.get("config_name","default"),"split":part["name"],"rows":part.get("num_examples")})
    return {"api":url,"revision":obj["sha"],"gated":obj.get("gated"),"declared_license":card.get("license"),
            "card_splits":splits, "pinned_card":"https://huggingface.co/datasets/"+repo+"/blob/"+obj["sha"]+"/README.md"}

def osc():
    url="https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_LOW-baseline_profile.json"
    data, final=fetch(url);profile=json.loads(data)["profile"]
    controls={key for item in profile["imports"] for group in item.get("include-controls",[]) for key in group.get("with-ids",[])}
    return {"url":final,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"title":profile["metadata"]["title"],"explicit_control_ids":len(controls)}

def concrete():
    url="https://archive.ics.uci.edu/static/public/165/data.csv"
    data, final=fetch(url);reader=csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    records=list(reader)
    if len(records)!=1030 or len(reader.fieldnames)!=9:raise ValueError("Unexpected release shape")
    return {"url":final,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"rows":len(records),"fields":reader.fieldnames}

def nasa():
    query="select top 2 pl_name,pl_orbper,pl_orbpererr1,pl_orbpererr2,pl_orbperlim,default_flag,pl_refname from ps where pl_name='Kepler-22 b' order by default_flag desc,pl_refname"
    data,final=fetch("https://exoplanetarchive.ipac.caltech.edu/TAP/sync",{"query":query,"format":"json"})
    rows=json.loads(data)
    if len(rows)!=2 or any(r["pl_name"]!="Kepler-22 b" for r in rows):raise ValueError("Unexpected table shape")
    return {"url":final,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"rows":len(rows),"fields":list(rows[0]),
            "distinct_references":len({r["pl_refname"] for r in rows}),"period_days":[r["pl_orbper"] for r in rows]}

def neon():
    data, final=fetch("https://data.neonscience.org/api/v0/products/DP1.10055.001")
    meta=json.loads(data)["data"]
    return {"url":final,"product_code":meta["productCode"],"product_name":meta["productName"],
            "listed_sites":len(meta.get("siteCodes",[])),"scope":"Public product metadata"}

def run(task):
    label, func = task
    try:return label,func()
    except Exception as e:return label,{"error":str(e)[:250]}

if __name__=="__main__":
    jobs=[(repo,lambda repo=repo: hub(repo)) for repo in HF]
    jobs.extend([("NIST OSCAL low baseline",osc),("UCI concrete",concrete),("NASA planetary systems",nasa),("NEON plant phenology",neon)])
    with ThreadPoolExecutor(max_workers=7) as pool:
        out=dict(pool.map(run,jobs))
    (HERE/"public-checks.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    for name,record in out.items():
        print(name,record.get("error") or {k:v for k,v in record.items() if k in ("revision","declared_license","card_splits","rows","explicit_control_ids","listed_sites","period_days","distinct_references")})
