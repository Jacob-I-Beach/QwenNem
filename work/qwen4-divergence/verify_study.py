"""Regrade the experiments and verify the working atlas and ordinary local model."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
import hashlib
import json
import math
import subprocess
import tempfile
import zipfile

from study import HERE,OUT,ROOT,RUNS,HISTORY,FRESH,read,gold
from trace_data import digest,trace
from tensor_atlas import records
from packets import grade
from semantic_score import semantic_grade
from compare_weights import make_task,extract,Checks,public_case
from family_edit import TRANSFER,ANCHORS,select
from tensor_tasks import grade_response,prompt
from shared_replay import rows_for,counts
import experiment as ex

def verify_small_reconstruction():
    import prepare_hybrid as ph
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        root=Path(tmp);models=root/"weights";models.mkdir()
        a=models/"mini-UD-IQ4_XS-00001.gguf";b=models/"mini-UD-IQ4_XS-00002.gguf"
        a.write_bytes(b"abcdefgABCDEFG");b.write_bytes(b"second-shard")
        stock=b"abXYefg12CDEFG";parts=[("first",2,2),("later",7,2)]
        regions=[{"name":n,"offset":o,"span":l,"dims":[1],"ty":0,"sha256":hashlib.sha256(stock[o:o+l]).hexdigest()} for n,o,l in parts]
        doc={"base_first_shard_sha256":digest(a),"shared_second_shard_sha256":digest(b),"stock_repository":"test","stock_revision":"test","range_bytes":4,"regions":regions}
        previous=(ph.MODELS,ph.get_range);ph.MODELS=models
        try:
            ph.get_range=lambda url,start,end,size:stock[start:end+1]
            ph.materialize(doc,root/"ok")
            assert (root/"ok/stock-tensors.bin").read_bytes()==b"XY12" and read(root/"ok/bindings.json")["tensors"]["later"]["offset"]==2
            ph.get_range=lambda url,start,end,size:b"0"*(end-start+1)
            try:ph.materialize(doc,root/"bad")
            except ValueError:pass
            else:raise RuntimeError("Corrupted tensor reconstruction accepted")
            assert not (root/"bad").exists()
        finally:ph.MODELS,ph.get_range=previous

class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.tables=0
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t=="table":self.tables+=1
        if t in ("a","img"):self.links.append(a.get("href") or a.get("src"))

def verify():
    atlas=read(OUT/"tensor-atlas.json");assert atlas["rows"]==records() and len(atlas["rows"])==912 and atlas["stored_name_patterns"]==49
    assert len({r["name"] for r in atlas["rows"]})==912 and sum(r["differs_from_stock"] for r in atlas["rows"])==78
    for n,key in (("protocol.json","source_sha256"),("tensor-edit-protocol.json","source_sha256"),("shared-prefix-protocol.json","code")):
        assert all(digest(HERE/f)==h for f,h in read(OUT/n)[key].items())
    prior=read(ROOT/"outputs/Qwen4-backend-study/weight-audit.json")
    for src,wanted in zip(sorted((ex.APP/"models").glob("*UD-IQ4_XS*.gguf")),[prior["first_shard_local_sha256"],prior["shared_second_shard_sha256"]],strict=True):
        assert digest(src)==wanted
    primary=read(OUT/"results.json");m=read(OUT/"mechanism-summary.json");raw=read(OUT/"tensor-edit-results.json")
    assert primary["diagnostic_sha256"]==digest(OUT/"runtime/rustingstrata-probe.exe") and raw["engine_sha256"]==digest(OUT/"runtime/rustingstrata-replay.exe")
    assert m["affected_release_answers_reproduced"] and len(primary["runs"])==9 and all(q["valid"] for q in m["interventions"].values())
    for r in primary["runs"]:
        target=gold(r["seed"])
        assert semantic_grade(r["answer"],target)==r["semantic"] and grade(r["answer"],target)==r["literal"]
        t=trace(RUNS/r["name"]);assert len(t["committed"])==r["usage"]["completion_tokens"] and r["usage"]["prompt_tokens"]==131072 and r["timings"]["cache_n"]==0
        assert digest(t["root"]/"prefill.f32")==r["prefill_sha256"] and t["placement_hash"]==r["placement_sha256"]
    rt=read(OUT/"routing-at-fork.json");assert rt["output_position"]==m["pairs"]["placement_with_drafts"]["fork"]["one_based_position"] and len(rt["layers"])==40
    for x in rt["layers"]:
        a,b=[{v['expert']:v['device'] for v in x[n]} for n in ("smaller_placement","larger_placement")];both=a.keys()&b.keys()
        assert len(a)==len(b)==8 and len(both)==x["overlap"] and sum(a[e]!=b[e] for e in both)==x["shared_ids_on_different_devices"]
    assert len(raw["anchors"])==8 and len(raw["transfer"])==3 and raw["selected"]==select(raw["anchors"])
    maps={r["engine"]["placement_sha256"] for r in raw["anchors"]+raw["transfer"]};assert len(maps)==1
    g=Checks();n=0
    for cat in ("anchors","transfer"):
        for model in raw[cat]:
            assert model["engine"]["slots"]==1030
            for v in model["runs"]:
                k=v["task"]
                if cat=="transfer":
                    text=prompt(k);r=grade_response(k,v["answer"],g)
                else:
                    text,_=make_task(k);r=g.hidden(k,public_case(k),{},extract(k,v["answer"]))
                assert r["pass"]==v["grade"]["pass"] and r["correct"]==v["grade"]["correct"] and r["total"]==v["grade"]["total"]
                assert hashlib.sha256(text.encode()).hexdigest()==v["prompt_sha256"];n+=1
    assert n==44 and not (HERE/"tensor-range-cache/official-ranges.bin").exists()
    rec=read(OUT/"selected-hybrid-recipe.json");receipts=read(OUT/"stock-region-digests.json");assert len(receipts["regions"])==78
    assert all(v in receipts["regions"] for v in rec["regions"]) and rec["range_bytes"]==sum(v["span"] for v in rec["regions"])
    assert len(rec["regions"])==26*int(rec["selected_mask"]).bit_count();verify_small_reconstruction()
    opt=OUT/"optional-hybrid";opt_receipt=read(opt/"receipt.json")
    assert opt_receipt["all_region_hashes_matched"] and opt_receipt["entry_smoke"]["return_code"]==0
    assert digest(opt/"stock-tensors.bin")==opt_receipt["data_sha256"] and digest(opt/"bindings.json")==opt_receipt["bindings_sha256"]
    if "launcher_sha256" in opt_receipt:
        assert digest(opt/"Try Mixer Hybrid.cmd")==opt_receipt["launcher_sha256"] and digest(opt/"ask_candidate.py")==opt_receipt["client_sha256"]
    assert opt_receipt["data_bytes"]==rec["range_bytes"] and (opt/"LICENSE-2.0.txt").exists()
    from hybrid_long import SEED as long_seed,PACKETS as long_data
    three=read(OUT/"hybrid-long-results.json");long_gold=read(long_data/f"{long_seed}-key.json")
    assert len(three["runs"])==2 and {v["condition"] for v in three["runs"]}=={"selected","edited"} and len({v["engine"]["actual_map_sha256"] for v in three["runs"]})==1
    for v in three["runs"]:
        assert v["engine"]["context"]==135168 and v["engine"]["slots"]==1025 and v["usage"]["prompt_tokens"]==131072
        assert v["timings"]["cache_n"]==0 and semantic_grade(v["answer"],long_gold)==v["semantic"]
    from expert_replay import run_arm
    cache=read(OUT/"expert-cache-replay.json")
    assert all(run_arm(a)==cache["arms"][a] for a in ("B","C"))
    replay=read(OUT/"shared-prefix-results.json");assert len(replay["runs"])==4
    a,b=rows_for(HISTORY),rows_for(FRESH);assert a==replay["numeric_rows"]["discovery"] and b==replay["numeric_rows"]["transfer"]
    t=sorted(v["higher_slot_logit_gap"] for v in a)[math.ceil(.1*len(a))-1];assert t==replay["threshold_logit_gap"] and counts(b,t)==replay["metrics"]["transfer"]["all"]
    locked=read(OUT/"margin-threshold.json");assert locked["threshold_logit_gap"]==t and locked["discovery"]==counts(a,t)
    seeds=[json.loads(l) for l in (OUT/"teacher-seeds.jsonl").read_text(encoding="utf8").splitlines()];assert len(seeds)==3 and all(s["verification"]["passed"] for s in seeds)
    source=(OUT/"report.html").read_text(encoding="utf8")
    links=Links();links.feed(source);assert links.tables>=6
    for name in ("tensor-atlas.html","routing-at-fork.html"):links.feed((OUT/name).read_text(encoding="utf8"))
    for url in links.links:
        if url and not urlsplit(url).scheme:assert (OUT/unquote(urlsplit(url).path)).exists(),url
    with zipfile.ZipFile(OUT/"research-kit.zip") as z:
        assert not z.testzip() and "runtime/LICENSE.md" in z.namelist()
        assert not any(n.endswith((".key","routes.bin","committed.json","prefill.f32")) for n in z.namelist())
        for name in z.namelist():
            if name.endswith(".py"):compile(z.read(name),name,"exec")
    assert ex.get(ex.PUBLIC,"/health")["status"]=="ok" and ex.get(ex.PUBLIC,"/v1/models")["data"][0]["meta"]["n_ctx"]==135168
    assert {"workspace_checks","local-notes"}<=set(x["name"] for x in ex.get(ex.PUBLIC,"/api/mcp")["servers"])
    print("Verified 912 tensor entries, three token interventions, 640 expert assignments, 44 regraded family responses, four shared-prefix traces, both 128K candidate comparisons, the usable optional package, teacher cases, report links and the ordinary local service.")
if __name__=="__main__":verify()
