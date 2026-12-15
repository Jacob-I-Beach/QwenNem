"""Pin published results and choose public math items without selecting on model outcomes."""
import hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
import requests
from projects import HERE,ROOT,OUT
from run import put,sha,read
sys.path.insert(0,str(ROOT/"work/qwen4-eval/deps"));import _duckdb as duck
SWE_REV="40f164d5b8f1d249bf95a6df8b74b577fd8e519d"
SWE=[
 ("opus4","20250802_mini-v1.0.0_claude-4-opus-20250514","1.0.0"),
 ("gpt5_medium","20250807_mini-v1.7.0_gpt-5","1.7.0")]
CONFIG="anthropic/claude-opus-4"
def request(u):
    r=requests.get(u,timeout=30);r.raise_for_status();return r
def mathdb():
    c=duck.connect();d=HERE/"archives/extensions";d.mkdir(exist_ok=True,parents=True)
    c.execute("SET extension_directory = '"+d.as_posix()+"'");c.execute("LOAD httpfs");c.execute("SET http_timeout=40")
    return c
def hf(name):
    repo="MathArena/"+name;meta=request("https://huggingface.co/api/datasets/"+repo).json();rev=meta["sha"]
    p=next(x["rfilename"] for x in meta["siblings"] if x["rfilename"].endswith(".parquet"))
    return {"repo":repo,"revision":rev,"file":p,"url":f"https://huggingface.co/datasets/{repo}/resolve/{rev}/{p}",
            "license":meta.get("cardData",{}).get("license")}
def main():
    rows={};sources={}
    for arm,folder,version in SWE:
        base=f"https://raw.githubusercontent.com/SWE-bench/experiments/{SWE_REV}/evaluation/verified/{folder}/"
        r=request(base+"per_instance_details.json");meta=request(base+"metadata.yaml")
        data=r.json();assert len(data)==500 and all(type(v["resolved"]) is bool for v in data.values())
        rows[arm]={k:v["resolved"] for k,v in data.items()}
        score=sum(rows[arm].values());assert f"resolved: {round(100*score/500,1)}" in meta.text
        sources[arm]={"folder":folder,"metadata_url":base+"metadata.yaml","result_url":base+"per_instance_details.json","sha256_download":sha(r.content),
                      "mini_swe_agent_version":version,"passed":score,"total":500}
    assert rows["opus4"].keys()==rows["gpt5_medium"].keys()
    put(OUT/"archived-swe.json",{"provider":"SWE-bench maintainers / mini-SWE-agent submissions","revision":SWE_REV,
        "condition":"Different historical mini-SWE-agent versions; the published GPT-5 run is medium effort. Local Qwen did not run this 500-issue suite.",
        "sources":sources,"by_issue":{k:{a:rows[a][k] for a in rows} for k in sorted(rows["opus4"])}})
    source=hf("aime_2025_outputs");questions=hf("aime_2025")
    c=mathdb()
    # Selection sees IDs only, before querying a single historical score. The six ordinal groups span both contests.
    ids=[r[0] for r in c.execute("select distinct problem_idx from read_parquet(?) where model_config=? order by problem_idx",[source["url"],CONFIG]).fetchall()]
    assert len(ids)==30
    selected=[min(ids[i:i+5],key=lambda x:sha("local-qwen-opus-2025-v1/"+str(x))) for i in range(0,30,5)]
    protocol={"frozen_epoch":time.time(),"outputs":source,"questions":questions,"model_config":CONFIG,
              "source_order_ids":ids,"six_preselected_ids":selected,"selection":"Smallest fixed SHA-256 in each consecutive block of five published problem IDs. Selection was made blind to the archived answers and outcomes.",
              "model_source":"https://github.com/eth-sri/matharena/blob/main/configs/models/anthropic/claude-opus-4.yaml",
              "competition_source":"https://github.com/eth-sri/matharena/blob/main/configs/competitions/aime/aime_2025.yaml",
              "original_config":{"served_alias":"claude-opus-4-0","display":"Claude-Opus-4.0 (Think)","max_output_tokens":32000,"thinking_budget":31000,"temperature":1,
                    "identity_qualification":"Archive identifies the original Opus 4.0 family through the benchmark's provider alias. A per-response dated API model ID is not available in the score columns."},
              "primary":"One new Qwen draw per problem, the archived first-index Opus draw on the same text and integer target. Report all available Opus draws alongside the first-index metric.",
              "local_mode":{"tools":[],"temperature":1,"seed":107731,"effort":"high","thinking_budget":31000,"max_tokens":32000,"wall_seconds":900},
              "grading":"Use the final boxed integer; for unboxed text accept one unambiguous explicit final integer, and log the parsing path. Report agreement with the published integer keys.",
              "limits":"This is a public historical math diagnostic. Common problem text and scoring targets; model-specific samplers, runtime, date and possible pretraining exposure differ. Do not pool with the fresh project score."}
    lock=OUT/"public-math-lock.json"
    if lock.exists():
        old=read(lock);protocol["frozen_epoch"]=old["frozen_epoch"];assert old==protocol
    else:put(lock,protocol)
    # Access only the archived user message, IDs, labels, and published success/usage columns. No historical model reasoning is read or used.
    taskdata={};arch={}
    for k in selected:
        prompt_table=c.execute("select problem,answer from read_parquet(?) where problem_idx=?",[questions["url"],k]).fetchall()
        assert len(prompt_table)==1
        prob,ans=prompt_table[0]
        observed=c.execute("select model_name,idx_answer,user_message,gold_answer,correct,input_tokens,output_tokens from read_parquet(?) where model_config=? and problem_idx=? order by idx_answer",[source["url"],CONFIG,k]).fetchall()
        assert observed and len({r[1] for r in observed})==len(observed)
        prompts={r[2] for r in observed};assert len(prompts)==1
        exact=next(iter(prompts));assert prob.strip() in exact and all(int(str(r[3]))==int(ans) for r in observed)
        taskdata[str(k)]={"id":k,"prompt":exact,"answer":int(ans),"prompt_sha256":sha(exact)}
        arch[str(k)]=[{"display":r[0],"draw":r[1],"correct":bool(r[4]),"input_tokens":r[5],"output_tokens":r[6]} for r in observed]
    c.close();put(HERE/"archives/math-tasks.json",taskdata);put(OUT/"archived-math-scores.json",arch)
    print("Pinned 500 archived SWE issues and",len(taskdata),"identical historical math prompts; all reference score columns matched their keys.")
if __name__=="__main__":main()
