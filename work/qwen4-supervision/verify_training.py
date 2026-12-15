from collections import Counter
import json
import numpy as np
from curriculum import HERE,OUT,PREV,rows,put,sha
from device import study
import fit as r1

def main():
    lock=study.get(OUT/"candidates-lock.json");plan=study.get(OUT/"study-lock.json")
    assert sha(OUT/"study-lock.json")==lock["protocol_sha256"] and sha(PREV/"reserved-projects.zip")==plan["previous_reserve_sha256"]
    assert sha(OUT/"future-replication.zip")==plan["future_reserve_sha256"]
    assert lock["actual_shard_sha256"]==plan["base_lineage"]
    bynative={r["id"]:r for r in rows(HERE/"raw/items.jsonl")};mapping=study.get(HERE/"data/map.json")
    counts={};refs={};base=(HERE/"original/mixer.q8").read_bytes()
    for a in ("decision","final"):
        with np.load(OUT/a/"rank4.npz") as f:assert r1.merged(f["B"]@f["A"],base)[0]==(OUT/a/"mixer.q8").read_bytes()
        assert sha(OUT/a/"mixer.q8")==lock["weight_sha256"][a]
        examples=rows(HERE/"data"/(a+".jsonl"));pos=rows(HERE/"tables"/a/"captures/data/positions.jsonl")
        c=Counter(p["id"] for p in pos);counts[a]=dict(c)
        assert all(2<=n<=8 for n in c.values()) and set(c)=={r["id"] for r in examples}
        ids={x["id"] for x in examples if x["split"]=="train"}
        refs[a]={"train_positions":sum(c[i] for i in ids),"full_target_tokens":sum(bynative[mapping[a][i]]["target_tokens"] for i in ids),
                 "full_input_tokens":sum(bynative[mapping[a][i]]["input"] for i in ids),"validation_positions":sum(c[i] for i in c if i not in ids)}
    assert counts["decision"]==counts["final"] and len(set(lock["weight_sha256"].values()))==3
    put(OUT/"training-audit.json",{"same_scored_positions_per_example":True,"base_shards_verified":True,"independently_remerged_both_exports":True,
        "per_arm":refs,"note":"Full teacher-forced forward-token counts differ by supervision format. Gradient positions, case weights, order and optimizer steps were matched."})
    print(refs)
if __name__=="__main__":main()
