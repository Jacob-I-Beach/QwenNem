"""Give the same compact evidence to every reference model and direct local Qwen."""
import argparse
import gzip
from pathlib import Path
import archive
import field as f
import ledger_trial
import source_audit
from trials import retry


def packets():
    for seed in archive.SEEDS+ledger_trial.SEEDS:
        original=seed in archive.SEEDS
        root=f.HERE/("long-packets" if original else "ledger-followup")
        p=root/(str(seed)+("-full.txt.gz" if original else ".txt.gz"))
        text=gzip.decompress(p.read_bytes()).decode();info=f.read(root/(str(seed)+".json"))
        q=info["question"];packet,ids,_=archive.retrieve(text,q,True)
        yield seed,text,q,packet,(info["gold"] if original else info["key"]),ids


def freeze():
    dst=f.OUT/"equal-evidence-protocol.json"
    if dst.exists():raise FileExistsError(dst)
    f.put(dst,{"utc":f.now(),"source":f.sha(Path(__file__).read_bytes()),
       "status":"Additional matched evidence control after seeing original raw/full and local high retrieval results, before hosted compact replies and fresh local archive inference.",
       "design":"Use identical byte strings for GPT-4o, GPT-4.1 and direct Qwen on all six archived questions after the same ID-and-name selector. Also show existing high-thinking Qwen on those exact strings. Common system, no tools, greedy decoding, 2304 output tokens. The hosted snapshots expose their ordinary direct generation. Compare both content and loss or acceptance of a machine-usable response. Original two records are retrospective. The four new archived questions were fixed in a separate lock.",
       "packet_sha256":{str(seed):f.sha(p) for seed,_,_,p,_,_ in packets()}})


def run(local):
    lock=f.read(f.OUT/"equal-evidence-protocol.json");assert f.sha(Path(__file__).read_bytes())==lock["source"]
    original=f.read(f.OUT/"long-protocol.json");rows=[];folder=f.HERE/"equal-evidence"
    def collect():
        for i,(seed,text,q,packet,key,ids) in enumerate(packets()):
            assert f.sha(packet)==lock["packet_sha256"][str(seed)]
            arms=("qwen",) if local else (("4o","4.1") if i%2==0 else ("4.1","4o"))
            for provider in arms:
                path=folder/(str(seed)+"-"+provider+".json")
                if path.exists():rows.append(f.read(path));continue
                if local:f.ex.post(f.LAB,"/slots/0?action=erase",{})
                messages=[{"role":"system","content":original["system"]},{"role":"user","content":packet}]
                a,m=retry(lambda:f.chat(provider,messages,archive.CAP,"equal-evidence-"+str(seed),toolset=[],high=False,timeout=300))
                ans=a["content"] or ""
                grade=source_audit.score(ans,text,key,archive.QUOTED.findall(q))
                r={"seed":seed,"provider":provider,"mode":"direct","packet_sha256":f.sha(packet),"selected_records":len(ids),
                   "answer":ans,"meta":m,"grade":grade}
                f.put(path,r);rows.append(r);print("Equal evidence",seed,provider,grade["user_requested_content"]["titles"],flush=True)
    if local:
        with f.local_engine("equal-evidence"):collect()
    else:collect()
    f.put(f.OUT/("equal-evidence-local.json" if local else "equal-evidence-references.json"),{"runs":rows,"utc":f.now()})


if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("stage",choices=("freeze","local","references"));step=a.parse_args().stage
    if step=="freeze":freeze()
    else:run(step=="local")
