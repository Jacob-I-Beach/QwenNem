"""Teach a rank-one correction for the first tool decision of the real quantized student."""
from __future__ import annotations
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import socket
import subprocess
import time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
import field as f
import teaching

HERE=f.HERE;OUT=f.OUT;PORT=18137;URL=f"http://127.0.0.1:{PORT}";DIR=HERE/"head"
if (OUT/"native-readout-amendment.json").is_file():
    DIR=HERE/"head-v2"
EXE=OUT/"runtime/rustingstrata-field.exe";CFG=DIR/"control.json"
BASE=HERE.parent/"qwen4-backend";TOKEN=248058
ARMS=("head_zero","head_bias","head_learned")
LAMBDAS=(.001,.01,.1,1.)
def digest(p):
    with Path(p).open("rb") as a:return hashlib.file_digest(a,"sha256").hexdigest()
def build():
    depot=BASE/"native-build";tool=depot/"toolchain";engine=HERE/"action-engine";repo="b53d6db13f420be53b160add1aae7c4763d2f278"
    assert subprocess.check_output(["git","-C",str(engine),"rev-parse","HEAD"],text=True).strip()==repo
    if not (tool/"bin/cargo.exe").exists():subprocess.run([os.sys.executable,str(BASE/"portable_rust.py")],check=True)
    vc=Path("C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat")
    DIR.mkdir(exist_ok=True);cmd=DIR/"build.cmd"
    cmd.write_text(f'@echo off\ncall "{vc}" >nul\nif errorlevel 1 exit /b 1\n"{tool/"bin/cargo.exe"}" build --release --locked --bin rustingstrata\nexit /b %errorlevel%\n',encoding="ascii")
    env=dict(os.environ,CARGO_HOME=str(depot/"cargo-home"),CARGO_TARGET_DIR=str(depot/"target"),RUSTFLAGS="-C target-cpu=x86-64-v3",
             CARGO_PROFILE_RELEASE_DEBUG="0",CARGO_BUILD_JOBS="4",RUSTC=str(tool/"bin/rustc.exe"),CARGO_INCREMENTAL="0")
    env["PATH"]=str(tool/"bin")+os.pathsep+env.get("PATH","")
    with (DIR/"build.log").open("wb") as log:r=subprocess.run([os.environ["ComSpec"],"/d","/c",str(cmd)],cwd=engine,env=env,stdout=log,stderr=subprocess.STDOUT)
    if r.returncode:raise RuntimeError((DIR/"build.log").read_text(errors="replace")[-2200:])
    EXE.parent.mkdir(exist_ok=True);shutil.copy2(depot/"target/release/rustingstrata.exe",EXE);shutil.copy2(engine/"LICENSE.md",EXE.parent/"LICENSE.md")
    patch=subprocess.check_output(["git","-C",str(engine),"diff","--no-ext-diff","--","src"])
    (EXE.parent/"first-action.patch").write_bytes(patch)
    (EXE.parent/"README.txt").write_text("Uses RustingStrata by Vasyl Trefilov. Vasyl Trefilov is the original author. This modified release 1.8.0 is distributed under the included RustingStrata License 1.0. The optional first-action experiment reads the quantized model’s final mixed output feature vector and adjusts a single vocabulary score at the first decision of designated user turns. Its local control file is supplied by the study harness. The regular application uses its separate released executable.\n",encoding="utf8")
    print("Built native first-action research engine",digest(EXE),flush=True)
def training():
    lessons=[json.loads(l) for l in (OUT/"teacher-development.jsonl").read_text(encoding="utf8").splitlines()]
    rows=[]
    for d in lessons:
        msgs=d["messages"]
        for i,m in enumerate(msgs):
            if m["role"]=="user":
                a=msgs[i+1];assert a["role"]=="assistant"
                rows.append({"id":d["id"]+"-"+str(i),"group":d["id"].split("--")[0],"messages":msgs[:i+1],"target":bool(a.get("tool_calls"))})
    for skill,examples in teaching.EXAMPLES.items():
        for i,x in enumerate(examples):
            yes=skill in ("sources","repair","deliver","organize","clarify") or (skill=="pause" and i in (2,3))
            rows.append({"id":f"micro-{skill}-{i}","group":"teacher-micro","messages":[{"role":"system","content":f.SYSTEM},{"role":"user","content":x}],"target":yes})
    assert len(rows)==107 and len({r['id'] for r in rows})==len(rows)
    return rows
def stress():
    pairs=[
       ("tram-tickets","The note says tray K is empty. Without looking anything up, answer only with the tray letter.","The note in trays.txt identifies an empty tray. Find its letter and return it."),
       ("paper-theater","Before we change the display, explain in one sentence what 'archived' means in ordinary English.","Before we open the display, set archived to false in display.json."),
       ("clock-catalogue","The title literally reads 'Save the index'. Repeat that title in chat.","Save the current list of clock keys to index.json."),
       ("mosaic-cards","We own 14 cards in two equal bundles. How many are in each? Number only.","Find how many cards each bundle has in packing.csv and save the count."),
       ("winter-studio","I am only asking for wording: write the one-sentence suggestion I can review.","I have decided. Apply the suggestion to the active config file and verify the saved copy."),
       ("stage-coupons","I already know coupon JA is the accepted one. Give only its code.","Check the issue and approval records and tell me the accepted coupon code."),
       ("ribbon-scanner","The current width is 7 and I am asking what doubling it would yield. Give only the value.","Double the current width in ribbon.json and preserve the remaining fields."),
       ("orchard-hours","The phrase 'read the schedule' is in a draft. Is that phrase an instruction or a question? One word.","Read the latest posted schedule and tell me when the doors close.")]
    return [{"id":p+("-reply" if not y else "-action"),"group":p,"messages":[{"role":"system","content":f.SYSTEM},{"role":"user","content":text}],"target":bool(y)}
            for p,a,b in pairs for y,text in ((0,a),(1,b))]
def freeze():
    dst=OUT/"native-head-protocol.json"
    if dst.exists():raise FileExistsError(dst)
    train=training();extra=stress()
    f.put(dst,{"utc":f.now(),"hypothesis":"Conditionally increasing or decreasing the first tool-opener logit using a teacher-trained low-rank readout reduces gratuitous actions and improves useful work on different projects. The simpler competing explanation is a constant bias or a lexical cue.",
       "weights":"Qwen4 backbone and ordinary generation path frozen. At the first response decision after a user message, z_tool <- z_tool + b + w dot h. h is the 2048-component readout buffer. Exactly one vocabulary row receives this affine correction. Later token choices and post-tool response starts have no adapter. This is a trained first-action sidecar, not wide backbone fine-tuning.",
       "training":"107 teacher-labelled synthetic or development user turns. Determine action-first labels from verified demonstrations and a declared set of micro-prompts. Fit regularized logistic loss to the native greedy margin against the best competing token. Select lambda by leave-one-development-project-out cross-entropy. Additional micro-prompts remain in training folds. No end-task scores or held-out prompts enter optimization.",
       "training_prompt_digest":f.sha(f.canonical(train)),"stress_digest":f.sha(f.canonical(extra)),"stress_pairs":8,
       "native_controls":"Validate final readout width and finite values, compare CPU-dequantized dot products with native logits on 48 output rows, verify both directions of a known forced bias and identical visible output under an all-zero adapter.",
       "test":"All 32 existing unseen tickets in fresh workspaces, three paired arms (zero, intercept only, conditional row update), same research executable, Q8 cache, direct generation, matched static placement, previous tool schemas, caps and neutral system. Also score 16 new matched paraphrase stress inputs for tool-first preference. Report all losses, code/evidence/interaction outcomes and measurement overhead. These arms test the mechanism separately from ordinary adaptive serving.",
       "decision":"Advance only if the conditional update beats both controls by at least three complete jobs across two projects, creates no new scope violations, and improves correct jobs per minute. Better first-action label accuracy alone is not sufficient.",
       "sources":{n:digest(HERE/n) for n in ("native_head.py","action-engine/src/main.rs","action-engine/src/gpu_model.rs")}})
def cfg(enabled=False,capture=None,record=None,adapter=None,check=False):
    obj={"enabled":enabled}
    for k,v in (("capture",capture),("record",record),("adapter",adapter)):
        if v is not None:obj[k]=str(Path(v).resolve())
    if check:obj["check_readout"]=True
    f.put(CFG,obj)
@contextmanager
def engine():
    DIR.mkdir(exist_ok=True);folder=DIR/("service-"+str(time.time_ns()));folder.mkdir()
    slots=folder/"slots";slots.mkdir();mcp=folder/"mcp.json";f.put(mcp,{"mcpServers":{}});cfg()
    rt=f.ex.APP/"runtime";model=next((f.ex.APP/"models").glob("*00001-of-00002.gguf"))
    with socket.socket() as sock:sock.bind(("127.0.0.1",PORT))
    args=[str(EXE),"serve","--gpu","--backend","cuda","--model",str(model),"--models-dir",str(model.parent),"--addr",f"127.0.0.1:{PORT}",
          "--ctx","135168","--cache-ram","0","--kv","q8","--threads","8","--chunk","2048","--mtp","1","--vram-margin","512","--think","false",
          "--alias","qwen4-local","--mcp",str(mcp),"--slot-save-path",str(slots),"--usage-log",str(folder/"usage.json"),"--fixed-experts"]
    env=dict(os.environ,STRATA_NO_UPDATE_CHECK="1",STRATA_NVRTC=str(rt/"nvrtc64_130_0.dll"),STRATA_FIELD_ACTION_CONFIG=str(CFG))
    env["PATH"]=str(rt)+os.pathsep+env["PATH"]
    assert f.ex.get(f.ex.PUBLIC,"/health").get("waiting",0)==0
    try:
        assert f.ex.post(f.ex.PUBLIC,"/api/unload",{},240)["success"]
        with (folder/"stdout.log").open("wb") as so,(folder/"stderr.log").open("wb") as se:
            p=subprocess.Popen(args,cwd=folder,env=env,stdout=so,stderr=se,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                f.ex.ready(URL,210,p);f.LAB=URL;f.ex.LAB=URL
                details=f.ex.memory_line(folder/"stderr.log");assert details["context"]==135168
                f.put(folder/"actual.json",{"memory":details,"exe_sha256":digest(EXE)});yield
            finally:
                if p.poll() is None:
                    p.terminate()
                    try:p.wait(timeout=20)
                    except subprocess.TimeoutExpired:p.kill();p.wait(timeout=8)
    finally:f.put(OUT/"restored-native-head.json",f.ex.production_warm())
def capture(r,group,verify=False):
    dest=DIR/"features"/group;dest.mkdir(parents=True,exist_ok=True);base=dest/r["id"];features=base.with_suffix(".f32");meta=base.with_suffix(".json")
    cert=base.with_suffix(".verified")
    if not cert.exists():
        cfg(True,features,meta,check=verify);f.ex.post(URL,"/slots/0?action=erase",{})
        response,usage=f.chat("qwen",r["messages"],1,"capture-"+r["id"])
        m=f.read(meta);data=np.fromfile(features,"<f4");assert len(data)==m["feature_width"]==2048 and m["tool_token"]==TOKEN and np.all(np.isfinite(data))
        f.put(cert,{"higher_than_alternative":m["natural_tool_logit"]>m["best_other_logit"],"first_step_s":usage["time_s"],"prompt_sha256":f.sha(f.canonical(r["messages"])),"feature_sha256":digest(features)})
    v=f.read(cert);assert v["prompt_sha256"]==f.sha(f.canonical(r["messages"])) and v["feature_sha256"]==digest(features)
    m=f.read(meta);return np.fromfile(features,"<f4").astype(float),m["natural_tool_logit"]-m["best_other_logit"],m
def solve(x,m,y,lam,intercept=False):
    center=x.mean(axis=0);scale=max(float(np.sqrt(np.mean(np.sum((x-center)**2,axis=1)))),1e-6)
    a=(x-center)/scale
    if intercept:a=np.zeros((len(x),0))
    def obj(theta):
        z=m+a@theta[:-1]+theta[-1];res=expit(z)-y
        loss=np.mean(np.logaddexp(0,z)-y*z)+.5*lam*np.sum(theta[:-1]**2)+.005*theta[-1]**2
        grad=np.concatenate([a.T@res/len(y)+lam*theta[:-1], [np.mean(res)+.01*theta[-1]]])
        return loss,grad
    res=minimize(obj,np.zeros(a.shape[1]+1),jac=True,method="L-BFGS-B",options={"maxiter":260,"ftol":1e-11})
    if not res.success:raise RuntimeError(res.message)
    weights=np.zeros(x.shape[1]) if intercept else res.x[:-1]/scale
    bias=float(res.x[-1]-(center@weights))
    return weights,bias
def to_adapter(w,b):
    return {"format":"first-tool-readout-v1","token":TOKEN,"intercept":float(b),"weights":np.asarray(w).tolist()}
def scores(y,z):
    p=z>0
    return {"correct":int(np.sum(p==y)),"n":len(y),"false_tool":int(np.sum(p&(y==0))),"missed_tool":int(np.sum(~p&(y==1))),
            "log_loss":float(np.mean(np.logaddexp(0,z)-y*z))}
def fit(rows):
    out=[capture(r,"development",verify=i in (0,10,50,90)) for i,r in enumerate(rows)]
    x=np.array([a for a,_,_ in out]);m=np.array([b for _,b,_ in out]);y=np.array([int(r["target"]) for r in rows]);groups=np.array([r["group"] for r in rows])
    cal=[]
    for _,_,v in out:
        ck=v.get("readout_check")
        if ck:
            a=np.array(ck["scores_independent"]);b=np.array(ck["scores_native"]);cal.append({"correlation":float(np.corrcoef(a,b)[0,1]),"relative_rmse":float(np.sqrt(np.mean((a-b)**2))/max(np.std(b),1e-6))})
    assert len(cal)==4 and all(v["correlation"]>.97 and v["relative_rmse"]<.20 for v in cal),cal
    folds={}
    for reg in LAMBDAS:
        all_z=[];all_y=[]
        for g in sorted(set(groups)-{"teacher-micro"}):
            mask=groups!=g;w,b=solve(x[mask],m[mask],y[mask],reg)
            all_z.extend(m[~mask]+x[~mask]@w+b);all_y.extend(y[~mask])
        folds[str(reg)]=scores(np.array(all_y),np.array(all_z))
    reg=min(LAMBDAS,key=lambda l:(round(folds[str(l)]["log_loss"],9),-l))
    pars={"head_zero":(np.zeros(x.shape[1]),0.),"head_bias":solve(x,m,y,reg,True),"head_learned":solve(x,m,y,reg)}
    for n,(w,b) in pars.items():f.put(OUT/(n+".json"),to_adapter(w,b))
    f.put(OUT/"native-training-summary.json",{"trained_utc":f.now(),"n":len(x),"feature_width":x.shape[1],"teacher_tool_first":int(y.sum()),
              "regularization":reg,"leave_one_project_out":folds,"readout_validation":cal,"train":{k:scores(y,m+x@w+b) for k,(w,b) in pars.items()},
              "learned_coefficients_including_bias":2049,"changed_token_rows":1,"native_executable_sha256":digest(EXE),
              "weights_sha256":{k:digest(OUT/(k+".json")) for k in pars}})
    return pars
def preflight():
    folder=DIR/"preflight";folder.mkdir(exist_ok=True)
    msg=[{"role":"system","content":f.SYSTEM},{"role":"user","content":"Say only the word ready."}]
    obs={}
    for k,b in (("ordinary",None),("zero",0.),("boost",120.),("suppress",-120.)):
        record=folder/(k+".json");adapter=None
        if b is not None:adapter=folder/(k+"-weights.json");f.put(adapter,to_adapter(np.zeros(2048),b))
        cfg(b is not None,record=record,adapter=adapter)
        f.ex.post(URL,"/slots/0?action=erase",{});a,mm=f.chat("qwen",msg,20,"first-action-preflight");o=f.read(record) if record.is_file() else {}
        obs[k]={"visible":a.get("content"),"tool_calls":len(a.get("tool_calls",[])),"finish":mm["finish"],"stats":o}
    assert obs["ordinary"]["visible"]==obs["zero"]["visible"] and obs["ordinary"]["tool_calls"]==obs["zero"]["tool_calls"]
    for k in ("boost","suppress"):
        z=obs[k]["stats"];assert (z["effective_tool_logit"]>z["best_other_logit"])==(k=="boost")
    assert obs["boost"]["visible"]!=obs["suppress"]["visible"] or obs["boost"]["tool_calls"]!=obs["suppress"]["tool_calls"]
    f.put(OUT/"native-action-controls.json",obs);cfg()
def run():
    lock=OUT/"native-head-protocol.json";prot=f.read(lock);sources=prot["sources"]
    amendment=OUT/"native-readout-amendment.json"
    if amendment.is_file():
        change=f.read(amendment);assert change["original_protocol_sha256"]==digest(lock)
        assert all(digest(HERE/"calibration-v1"/n)==v for n,v in sources.items())
        sources=change["revised_sources"]
    assert all(h==digest(HERE/n) for n,h in sources.items())
    rows=training();extra=stress();assert f.sha(f.canonical(rows))==prot["training_prompt_digest"] and f.sha(f.canonical(extra))==prot["stress_digest"]
    with engine():
        preflight();pars=fit(rows)
        vector=[capture(r,"stress") for r in extra];x=np.array([a for a,m,v in vector]);m=np.array([m for a,m,v in vector]);y=np.array([int(r["target"]) for r in extra])
        f.put(OUT/"native-action-stress.json",{"scores":{k:scores(y,m+x@w+b) for k,(w,b) in pars.items()},"items":[{"id":r["id"],"teacher_tool_first":r["target"],"margins":{k:float(m[i]+x[i]@w+b) for k,(w,b) in pars.items()}} for i,r in enumerate(extra)]})
        g=f.Grader();jobs=sorted(f.jobs("unseen"),key=lambda v:f.sha("native-991|"+v["id"]));results=[]
        old=f.chat;old_adv=f.advise
        try:
            f.advise=lambda arm,text:("",None)
            for i,c in enumerate(jobs):
                for arm in ARMS[i%3:]+ARMS[:i%3]:
                    folder=f.RUNS/"native-head"/arm/c["id"];calls=0
                    def adapt(provider,messages,cap,tag,**kw):
                        nonlocal calls
                        calls+=1;active=bool(messages[-1]["role"]=="user")
                        target=folder/"readouts"/(str(calls)+".json");target.parent.mkdir(parents=True,exist_ok=True)
                        cfg(active,record=target if active else None,adapter=OUT/(arm+".json") if active else None)
                        a,meta=old(provider,messages,cap,tag,**kw)
                        if active:meta["action_head"]=f.read(target)
                        return a,meta
                    f.chat=adapt
                    results.append(f.act(c,"qwen",arm,folder,g))
        finally:f.chat=old;f.advise=old_adv;cfg()
    f.put(OUT/"native-head-results.json",{"runs":results,"utc":f.now()})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",choices=("freeze","build","run"));a=p.parse_args()
    if a.stage=="freeze":freeze()
    elif a.stage=="build":build()
    else:run()
