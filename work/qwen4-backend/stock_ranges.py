"""Materialize only the verified stock tensor regions. The primary model files are read-only inputs."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
from weight_audit import HERE,MODELS,OUT,UP,REV,QUANT,MIB,Header,get_range,changed_candidate,publish

STAGE=HERE/"stock-view"/"temporary-ranges"
DATA=STAGE/"official-ranges.bin"
INDEX=STAGE/"regions.txt"
def verify(first,data,index):
    rows=[tuple(map(int,l.split())) for l in index.read_text().splitlines()]
    checksum=hashlib.sha256()
    def feed(src,count):
        while count:
            part=src.read(min(count,8*MIB))
            if not part:raise OSError("Unexpected end of a model component")
            checksum.update(part);count-=len(part)
    with first.open("rb") as original,data.open("rb") as patch:
        current=0
        for a,b,start in rows:
            original.seek(current);feed(original,a-current)
            patch.seek(start);feed(patch,b-a);current=b
        original.seek(current);feed(original,first.stat().st_size-current)
    return checksum.hexdigest()

def stage():
    receipt=json.loads((OUT/"weight-audit.json").read_text())
    assert receipt["reconstruction_matches"] and receipt["edited_tensors_with_different_bytes"]==78
    first,second=sorted(MODELS.glob("*"+QUANT+"*.gguf"))
    if DATA.exists() and INDEX.exists():
        if verify(first,DATA,INDEX)!=receipt["official_first_shard_sha256"]:raise ValueError("Existing range pack differs")
        return first,second,DATA,INDEX
    block=16*MIB
    with first.open("rb") as f:h=Header(f.read(24*MIB))
    names=sorted(h.tensors,key=lambda n:h.tensors[n][0])
    total=first.stat().st_size;rows=[];packed=0
    for i,n in enumerate(names):
        if not changed_candidate(n):continue
        a=h.start+h.tensors[n][0];b=h.start+h.tensors[names[i+1]][0] if i+1<len(names) else total
        rows.append((a,b,packed));packed+=b-a
    assert packed==receipt["comparison_ranges_bytes"] and len(rows)==78
    if shutil.disk_usage(HERE).free<packed+3*1024**3:raise OSError("The verified ranges need 3.90 GiB plus working space.")
    STAGE.mkdir(exist_ok=True)
    tmp=STAGE/"official-ranges.partial"
    upname=first.name.replace("-abliterated","")
    url=f"https://huggingface.co/{UP}/resolve/{REV}/{QUANT}/{upname}"
    jobs=[(x,min(x+block,b),p+x-a) for a,b,p in rows for x in range(a,b,block)]
    def transfer(piece):
        start,end,offset=piece
        data=get_range(url,start,end-1,total)
        with tmp.open("r+b",buffering=0) as out:
            out.seek(offset);out.write(data)
    with tmp.open("wb") as f:f.truncate(packed)
    with ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(transfer,jobs))
    INDEX.write_text("".join(f"{a} {b} {p}\n" for a,b,p in rows),encoding="ascii")
    digest=verify(first,tmp,INDEX)
    if digest!=receipt["official_first_shard_sha256"]:raise ValueError("Staged stock representation failed its official SHA-256")
    tmp.replace(DATA)
    publish(OUT/"stock-view-verification.json",{"whole_first_shard_sha256":digest,"shared_second_shard_sha256":receipt["shared_second_shard_sha256"],
            "extra_bytes_for_stock_weights":packed,"full_first_shard_bytes":total,
            "saved_bytes_against_second_first_shard":total-packed,"regions":len(rows)})
    print("Stock view has the exact published first-shard digest with",round(packed/2**30,2),"GiB of extra ranges.",flush=True)
    return first,second,DATA,INDEX

if __name__=="__main__":stage()
