import json
from curriculum import HERE,OUT,sha,put
from device import study,lease
if __name__=="__main__":
    dest=HERE/"raw";lock=json.loads((OUT/"study-lock.json").read_text(encoding="utf8"));items=HERE/"data/capture.jsonl"
    assert lock["data_sha256"]["capture.jsonl"]==sha(items)
    if not (dest/"complete.json").exists():
        with lease("capture"):print(study.capture(items,dest,positions=13),flush=True)
