"""Establish physical checkpoint identity and validate the installed image files after GPU trials."""
import hashlib
import json
from pathlib import Path
import time
from study import HERE,ROOT,OUT,APP,get,put,sha,TARGET

def main():
    locked=get(OUT/"candidate-lock.json")
    shards={}
    for name,expected in locked["original_shards"].items():
        p=APP/"models"/name;actual=sha(p)
        if actual!=expected:raise RuntimeError("Installed shard differs from the pinned checkpoint")
        shards[name]={"sha256":actual,"bytes":p.stat().st_size}
    schema=get(ROOT/"outputs/Qwen4-divergence-study/tensor-atlas.json")
    t=next(r for r in schema["rows"] if r["name"]==TARGET)
    first=next((APP/"models").glob("*00001-of-00002.gguf"))
    with first.open("rb") as f:
        f.seek(t["byte_offset_in_shard"]);blob=f.read(t["byte_span_including_padding"])
    assert hashlib.sha256(blob).hexdigest()==locked["base_tensor_sha256"] and sha(OUT/"candidate/mixer.q8")==locked["candidate_sha256"]
    mem=[get(p) for p in sorted((HERE/"evaluation").glob("backend-*/identity.json"))]
    assert len(mem)>=3 and all(x["ctx"]==135168 for x in mem)
    assert {x["weight_sha256"] for x in mem}=={locked["base_tensor_sha256"],locked["candidate_sha256"]}
    put(OUT/"lineage.json",{"base_repo":"SC117/Qwen4-35B-A3B-abliterated-UD-GGUF","revision":locked["checkpoint_revision"],
        "public_base_manifest":"https://huggingface.co/api/models/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF/revision/"+locked["checkpoint_revision"],
        "stock_reference":"https://huggingface.co/Qwen/Qwen4-35B-A3B","shards":shards,"target_tensor":TARGET,
        "gguf_dimensions":t["shape_gguf"],"source_byte_offset":t["byte_offset_in_shard"],"source_bytes":len(blob),"source_sha256":locked["base_tensor_sha256"],
        "overlay_bytes":(OUT/"candidate/mixer.q8").stat().st_size,"overlay_sha256":locked["candidate_sha256"],
        "patched_tensors":1,"trainable_degrees_of_freedom":locked["rank"]*(256+8192),"native_runtime_sha256":sha(ROOT/"outputs/Qwen4-backend-study/runtime/rustingstrata-research.exe"),
        "capture_runtime_sha256":sha(HERE/"rustingstrata-weight-capture.exe"),"timestamp_epoch":time.time(),
        "description":"Exact edited base used in every frozen forward. A rank-four residual was fitted and merged into one Q8 tensor. No full-precision reconstructed ancestor was substituted."})
    images=ROOT/"outputs/Local-image-models";manifest=get(images/"model-manifest.json")
    for m in manifest["models"]:
        f=images/"models"/m["file"];assert f.stat().st_size==m["bytes"] and sha(f)==m["sha256"]
    assert manifest["wai_creator_sha256"]==next(x["sha256"] for x in manifest["models"] if x["file"].startswith("WAI"))
    put(images/"integrity.json",{"all_four_model_digests_independently_rechecked":True,
        "total_bytes":sum(m["bytes"] for m in manifest["models"]),"wai_creator_match":True,"at_epoch":time.time()})
    print("Both text GGUF shards and all four image weight files independently match their pinned digests.",flush=True)

if __name__=="__main__":main()
