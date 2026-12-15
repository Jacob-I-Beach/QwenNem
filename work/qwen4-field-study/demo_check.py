"""Exercise the published archive example through the ordinary desktop endpoint."""
import gzip
import time
import ask_archive
import field as f
import source_audit


def run():
    # The user-facing example is the first fresh test seed in the preregistered list.
    seed=428673;root=f.HERE/"ledger-followup";path=root/(str(seed)+".txt.gz")
    text=gzip.decompress(path.read_bytes()).decode();key=f.read(root/(str(seed)+".json"))["key"];result={}
    for route in ("records","qwen"):
        start=time.perf_counter()
        try:
            obj,meta=ask_archive.answer(text,route)
            result[route]={"answer":obj,"meta":meta,"score":source_audit.score_object(obj,key)}
        except (ValueError,KeyError) as e:
            result[route]={"abstained":True,"detail":str(e),"score":source_audit.score_object({},key)}
        result[route]["wall_s"]=time.perf_counter()-start
    assert result["records"]["score"]["titles"]==2
    model=f.ex.get(f.ex.PUBLIC,"/v1/models")["data"][0];health=f.ex.get(f.ex.PUBLIC,"/health")
    assert model["meta"]["n_ctx"]==135168 and health["status"]=="ok"
    f.put(f.OUT/"daily-demo-check.json",{"seed":seed,"routes":result,"utc":f.now(),"ordinary_model":model,"health":health})
    print("Daily archive example",[(k,v["score"]["titles"],round(v["wall_s"],2)) for k,v in result.items()],flush=True)


if __name__=="__main__":run()
