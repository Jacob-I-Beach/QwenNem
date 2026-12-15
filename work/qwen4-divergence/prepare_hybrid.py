"""Build an optional experiment manifest for the selected hybrid without replacing the installed weights."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=ROOT/"outputs/Qwen4-divergence-study"
sys.path.insert(0,str(HERE.parent/"qwen4-backend"))
from weight_audit import get_range,MODELS,QUANT,MIB
def read(p):return json.loads(Path(p).read_text(encoding="utf8"))
def sha_file(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def recipe():
    results=read(OUT/"tensor-edit-summary.json");receipts=read(OUT/"stock-region-digests.json");plan=read(OUT/"tensor-edit-protocol.json")
    mask=results["selected"];assert 0<mask<7
    regions=[r for r in receipts["regions"] if plan["factors"][r["family"]]&mask]
    assert len(regions)==26*mask.bit_count()
    doc={k:v for k,v in receipts.items() if k!="regions"};doc.update(selected_mask=mask,selected_label=results["discovery"][str(mask)]["label"],
         transfer_gate_met=results["met_fresh_gain_rule"],purpose="Optional research reconstruction of the hybrid chosen on discovery tasks.",
         range_bytes=sum(r["span"] for r in regions),regions=regions)
    (OUT/"selected-hybrid-recipe.json").write_text(json.dumps(doc,indent=2)+"\n",encoding="utf8")
    return doc
def materialize(doc,dest):
    first,second=sorted(MODELS.glob("*"+QUANT+"*.gguf"))
    if sha_file(first)!=doc["base_first_shard_sha256"] or sha_file(second)!=doc["shared_second_shard_sha256"]:raise ValueError("Installed model revision differs")
    dest=Path(dest).resolve()
    if dest.exists():raise FileExistsError("Choose a new directory for this research reconstruction")
    dest.parent.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(dest.parent).free<doc["range_bytes"]+512*MIB:raise OSError("Insufficient room for this subset and working space")
    stem=first.name.replace("-abliterated","")
    url=f"https://huggingface.co/{doc['stock_repository']}/resolve/{doc['stock_revision']}/{QUANT}/{stem}"
    with tempfile.TemporaryDirectory(dir=dest.parent) as scratch:
        temporary=Path(scratch)
        package=temporary/"hybrid";package.mkdir()
        data=package/"stock-tensors.bin";d={};pos=0
        with data.open("xb") as f:
            for r in doc["regions"]:
                h=hashlib.sha256();a=r["offset"];end=a+r["span"]
                for j in range(a,end,16*MIB):
                    part=get_range(url,j,min(end,j+16*MIB)-1,first.stat().st_size)
                    h.update(part);f.write(part)
                if h.hexdigest()!=r["sha256"]:raise ValueError(f"Stock range checksum differs for {r['name']}")
                d[r["name"]]={"offset":pos,"span":r["span"],"dims":r["dims"],"ty":r["ty"]};pos+=r["span"]
        assert pos==doc["range_bytes"]
        manifest={"format":"same-layout-gguf-v1","source":data.name,"tensors":d}
        (package/"bindings.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf8")
        package.rename(dest)
    print(dest/"bindings.json",flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--prepare",type=Path,help="Explicitly fetch the selected official ranges into a new directory.")
    a=p.parse_args();rec=recipe()
    if a.prepare:materialize(rec,a.prepare)
    else:print("Selected hybrid recipe:",rec["selected_label"],"stored bytes",rec["range_bytes"],flush=True)
