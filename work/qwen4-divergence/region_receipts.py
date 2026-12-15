"""Publish the hashes of the 78 official tensor regions certified by the whole-file reconstruction."""
import hashlib
import json
from pathlib import Path
from tensor_atlas import HERE,ROOT,OUT
def main():
    stage=HERE/"tensor-range-cache";source=stage/"official-ranges.bin"
    checks=json.loads((stage/"stock-view-verification.json").read_text(encoding="utf8"))
    evidence=json.loads((ROOT/"outputs/Qwen4-backend-study/weight-audit.json").read_text(encoding="utf8"))
    assert checks["whole_first_shard_sha256"]==evidence["official_first_shard_sha256"] and checks["regions"]==78
    atlas=json.loads((OUT/"tensor-atlas.json").read_text(encoding="utf8"))
    indexed={r["byte_offset_in_shard"]:r for r in atlas["rows"] if r["differs_from_stock"]}
    out=[]
    with source.open("rb") as inp:
        for line in (stage/"regions.txt").read_text().splitlines():
            a,b,pos=map(int,line.split());r=indexed[a];size=b-a;assert size==r["byte_span_including_padding"]
            h=hashlib.sha256();inp.seek(pos);remain=size
            while remain:
                chunk=inp.read(min(4*2**20,remain))
                if not chunk:raise IOError("Truncated verified region pack")
                h.update(chunk);remain-=len(chunk)
            out.append({"name":r["name"],"family":r["experimental_family"],"offset":a,"span":size,"dims":r["shape_gguf"],
                        "ty":r["ggml_type"],"sha256":h.hexdigest()})
    assert len(out)==78
    info={"stock_repository":"unsloth/Qwen4-35B-A3B-GGUF","stock_revision":evidence["stock_quant_revision"],
          "stock_first_shard_sha256":evidence["official_first_shard_sha256"],"base_first_shard_sha256":evidence["first_shard_local_sha256"],
          "shared_second_shard_sha256":evidence["shared_second_shard_sha256"],"regions":out}
    (OUT/"stock-region-digests.json").write_text(json.dumps(info,indent=2)+"\n",encoding="utf8")
    print("Computed individual SHA-256 receipts for 78 previously whole-file-verified tensor ranges.",flush=True)
if __name__=="__main__":main()
