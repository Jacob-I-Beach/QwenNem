"""Prospective follow-up: fit the identical CPU policy to post-formatter outcomes."""
from pathlib import Path
import analyse
import assistant_runtime as ag
import format_trial
import reply_format
import request_grade
import study as st
import transfer_learning as learning

ARM="delivered_fit"

def lock():
    dest=st.OUT/"delivered-reward-lock.json"
    if dest.exists():raise FileExistsError(dest)
    assert not list((st.HERE/"runs/replication").glob("*/*/receipt.json"))
    data=st.get(st.OUT/"primary-format.json");formatted={(v["job"],v["arm"]):v for v in data["items"]}
    rr,_=analyse.audited_rows("primary");by={(r["job"],r["arm"]):r for r in rr};cases=[]
    for _,p,c in st.items():
        if p["split"]!="primary":continue
        job=st.key(p,c);u=[]
        for route in st.rp.ROUTES:
            row=by[job,route];f=formatted[job,route]
            revised=dict(row,wall_s=row["wall_s"]+f["cpu_s"],request_grade=dict(row["request_grade"],**{"pass":f["rendered"]}))
            u.append(learning.utility(revised))
        cases.append({"job":job,"project":p["name"],"features":learning.feature_row(c["question"],ag.visible_manifest(p["files"])),"utility":u})
    model=learning.fit(cases);st.put(st.OUT/"delivered-route-coefficients.json",model)
    st.put(dest,{"utc":st.now(),"source_sha256":st.filehash(Path(__file__)),"model_sha256":st.filehash(st.OUT/"delivered-route-coefficients.json"),
       "hypothesis":"A routing policy trained on raw assistant replies may incorrectly learn that a valid answer embedded in prose has no value. Compare identical CPU features, regularization and four-action utility targets using formatted delivered outcomes instead. A ninth arm is inserted at varying positions without changing the relative ordering of the eight original replication arms. Its actual held-out job executions and its original and rendered scores are published separately. The first 32 jobs informed this supplementary design. The 16 new jobs are prospective.",
       "timing":"Only primary measurements were used. The output renderer itself receives no answer keys. Its raw vs rendered primary outcomes are the only training-label change, plus its measured CPU overhead."})

def validated():
    l=st.get(st.OUT/"delivered-reward-lock.json");assert l["source_sha256"]==st.filehash(Path(__file__)) and l["model_sha256"]==st.filehash(st.OUT/"delivered-route-coefficients.json")
    return st.get(st.OUT/"delivered-route-coefficients.json")

def run():
    st.validated();raw_choose,teach=learning.locked();fitted=validated()
    choose=lambda q,inventory:learning.predict(fitted,learning.feature_row(q,inventory))
    jobs=sorted((x for x in st.items() if x[1]["split"]=="replication"),key=lambda x:ag.digest("route-v1|"+st.key(x[1],x[2])))
    arms=st.ARMS+["learned","taught"]
    with st.laboratory("replication") as client,st.telemetry("replication"):
        for i,(author,p,c) in enumerate(jobs):
            order=arms[i%len(arms):]+arms[:i%len(arms)]
            if (i//len(arms))%2:order.reverse()
            order.insert(i%(len(arms)+1),ARM)
            for arm in order:
                note=teach(c["question"],ag.visible_manifest(p["files"])) if arm=="taught" else ""
                policy="learned" if arm in ("taught",ARM) else arm
                st.one(client,"replication",author,p,c,arm,policy,choose if arm==ARM else raw_choose,note)
    ordinary=[st.get(st.receipt_path("replication",p,c,a)) for _,p,c in jobs for a in arms]
    extra=[st.get(st.receipt_path("replication",p,c,ARM)) for _,p,c in jobs]
    st.put(st.OUT/"replication-receipts.json",{"split":"replication","trials":ordinary,"utc":st.now()})
    st.put(st.OUT/"delivered-reward-receipts.json",{"trials":extra,"utc":st.now()})
    analyse.write("replication");rformat=format_trial.score_split("replication")
    baseline={(x["job"],x["arm"]):x for x in rformat["items"]}
    originals={r["job"]:r for r in ordinary if r["arm"]=="learned"};comparisons=[];correct=0;secs=0
    for r,(_,p,c) in zip(extra,jobs):
        visible,kind=reply_format.render(c["question"],r["final"],p["files"])
        g=request_grade.corrected(r,c)
        good=g["pass"] if c.get("target") else g["scope_ok"] and r["stop"]=="end" and request_grade.artifact_matches(visible,c)
        root=st.receipt_path("replication",p,c,ARM).parent/"project"
        observed={f.relative_to(root).as_posix():st.filehash(f) for f in root.rglob("*") if f.is_file()};assert observed==r["final_hashes"]
        b=baseline[r["job"],"learned"]
        comparisons.append({"job":r["job"],"raw_trained_route":originals[r["job"]]["route"],"delivered_trained_route":r["route"],"raw_trained_rendered_pass":b["rendered"],
                            "delivered_trained_rendered_pass":bool(good),"delivered_trained_raw_pass":g["pass"],"seconds":r["wall_s"],"avoidable":g["avoidable_questions"]})
        secs+=r["wall_s"];correct+=bool(good)
    st.put(st.OUT/"delivered-reward-results.json",{"utc":st.now(),"n":len(extra),"rendered_complete":correct,"raw_complete":sum(v["delivered_trained_raw_pass"] for v in comparisons),
           "wall_s":secs,"jobs_per_min":60*correct/secs,"raw_trained_control":rformat["metrics"]["learned"],"cases":comparisons,
           "route_changes":sum(v["raw_trained_route"]!=v["delivered_trained_route"] for v in comparisons)})
    print("Delivered-utility router",correct,"of",len(extra),"held-out jobs",flush=True)

if __name__=="__main__":
    import sys
    lock() if sys.argv[1]=="lock" else run()
