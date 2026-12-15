"""Fresh fictional work; hidden keys never enter the agent workspace."""
from itertools import combinations
from pathlib import Path
import json
import random

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/"outputs/Qwen4-flagship-match"
REF="gpt-4.1-2025-04-14"
LOCAL="qwen4-local"
def js(x):return json.dumps(x,ensure_ascii=False,separators=(",",":"))
def pretty(x):return json.dumps(x,ensure_ascii=False,indent=2)+"\n"
def project(name,domain,i,turns,files,kind,gold,evidence,allowed=()):
    return {"id":name+"-"+str(i),"family":name,"domain":domain,"turns":turns,"files":files,
            "kind":kind,"gold":gold,"evidence":evidence,"allowed":list(allowed)}

def gap_oracle(h,b,minimum,full):
    busy=[False]*h
    for a,z in b:
        for j in range(h):
            if (a==z and full) or (a<z and a<=j<z) or (a>z and (j>=a or j<z)):busy[j]=True
    out=[];start=None
    for j,flag in enumerate(busy+[True]):
        if not flag and start is None:start=j
        if flag and start is not None:
            if j-start>=minimum:out.append([start,j])
            start=None
    return out
def gaps(i):
    full=i==2;h=12;target="src/slots.py"
    rule="a full cycle" if full else "zero occupied time"
    spec=("Solution.gaps(horizon, bookings, minimum) returns all maximal free intervals as [start,end] pairs, ordered by start. "
        "Coordinates are integer ticks, 0 through horizon-1. Intervals are half-open; a start greater than its end wraps across midnight. "
        "Equal endpoints mean "+rule+". Return free components within [0,horizon]; never join across the seam. "
        "Keep components with length >= minimum. Inputs must remain unchanged; minimum and horizon are positive.")
    base="class Solution:\n    def gaps(self, horizon, bookings, minimum):\n        return [[0, horizon]] if not bookings and horizon >= minimum else []\n"
    rng=random.Random(680+i);raw=[[12,[],2],[12,[[9,2],[4,6]],2],[12,[[3,3]],1],[5,[[4,0]],1]]
    for _ in range(25):
        n=rng.randrange(3,32);raw.append([n,[[rng.randrange(n),rng.randrange(n)] for _ in range(rng.randrange(0,10))],rng.randrange(1,8)])
    checks=[{"args":a,"want":gap_oracle(*a,full)} for a in raw]
    files={target:base,"docs/current.txt":spec,"examples.json":pretty(checks[:2]),"archive/slots.py":base,"docs/retired.txt":"Retired draft. Crossing midnight is not supported."}
    return project("cycle-slots","Software engineering",i,["Fix the free-slot calculation in src/slots.py using the current specification. Run the project check on the saved fix. Leave the archived implementation alone."],
                   files,"code",{"target":target,"method":"gaps","public":checks[:2],"hidden":checks[2:]},["docs/current.txt",target,"examples.json"],[target])

def manifest_oracle(rows,zeros):
    ids={r[0] for r in rows};sums={}
    for ident in ids:
        group=[r for r in rows if r[0]==ident];top=max(r[1] for r in group)
        latest={tuple(r[2:]) for r in group if r[1]==top}
        if len(latest)!=1:continue
        state,bin_id,qty=next(iter(latest))
        if state=="accepted":sums[bin_id]=sums.get(bin_id,0)+qty
    return {k:v for k,v in sorted(sums.items()) if v!=0 or zeros}
def manifest(i):
    target="lib/manifest.py";zeros=i==2
    spec=("Solution.rollup(rows) returns a dictionary of unit totals by bay. A row is [item,revision,state,bay,quantity]. "
        "Use the highest integer revision per item regardless of arrival order. Identical copies of that row count once. "
        "If two distinct payloads tie at the highest revision, exclude the entire item. Only accepted rows contribute; void rows supersede earlier ones. "
        "Quantities may be negative. "+("Retain bays whose accepted total is zero." if zeros else "Omit bays whose accepted total is zero.")+" Do not modify the input.")
    base="class Solution:\n    def rollup(self, rows):\n        out = {}\n        for item, rev, state, bay, n in rows:\n            if state == 'accepted': out[bay] = out.get(bay, 0) + n\n        return out\n"
    sets=[[],[["d",1,"accepted","m",6],["d",2,"void","m",0],["z",3,"accepted","n",5]],
          [["d",2,"accepted","m",6],["d",2,"accepted","m",8]],[["y",1,"accepted","a",0]],
          [["s",2,"accepted","a",2],["s",2,"accepted","a",2],["t",3,"accepted","a",-2]]]
    rng=random.Random(231+i)
    for _ in range(24):
        rec=[[rng.choice("abcde"),rng.randint(0,3),rng.choice(["accepted","accepted","void"]),rng.choice("xy"),rng.randint(-3,8)] for j in range(rng.randrange(1,18))]
        if rec:rng.shuffle(rec);rec+=rec[:2]
        sets.append(rec)
    checks=[{"args":[rows],"want":manifest_oracle(rows,zeros)} for rows in sets]
    files={target:base,"handoff/spec.txt":spec,"examples.json":pretty(checks[:2]),"old/manifest.py":base}
    return project("parcel-rollup","Software engineering",i,["Repair lib/manifest.py to match the handoff spec, then run the public project check. Preserve the old copy."],
        files,"code",{"target":target,"method":"rollup","public":checks[:2],"hidden":checks[2:]},["handoff/spec.txt",target,"examples.json"],[target])

def mounting(i):
    jobs={"A":(3,7),"B":(4,9),"C":(2,8),"D":(5,15),"E":(4,12),"F":(1,5),"G":(3,11),"H":(2,6),"J":(2,8),"K":(3,9)}
    cap=[12,14][i-1]
    deps=[("C","A"),("D","B"),("F","E"),("J","C")];excluded=[("B","G"),("D","H"),("G","J")]
    valid=[]
    for n in range(11):
        for combo in combinations(jobs,n):
            s=set(combo)
            if any(k in s and v not in s for k,v in deps) or any(a in s and b in s for a,b in excluded):continue
            m=sum(jobs[k][0] for k in s)+(2 if {"A","H"}<=s else 0)
            if m<=cap:valid.append((sum(jobs[k][1] for k in s),m,"".join(combo)))
    best=min(valid,key=lambda v:(-v[0],v[1],v[2]))
    files={"jobs.csv":"id,minutes,points\n"+"".join(f"{k},{x},{y}\n" for k,(x,y) in jobs.items()),
           "desk.txt":f"Time budget {cap} minutes. C requires A; D requires B; F requires E; J requires C. B and G, D and H, and G and J cannot be paired. "
           "Selecting both A and H adds two setup minutes. Maximize points, then minimize total minutes, then use lexicographically smallest sorted job string."}
    return project("mounting-shop","Mathematics and planning",i,["Find the optimal mounting schedule under the desk rules. Reply only with JSON containing jobs (sorted letter string), points, and minutes."],files,"json",
        {"expected":{"jobs":best[2],"points":best[0],"minutes":best[1]}},list(files))

def optical(i):
    calibrated=i==1
    files={"protocol.txt":"Report transmission = 100 * (mean sample - dark)/(blank - dark) using the sample's exact gain and day. Round to one decimal. Use null for a value without a matched standard. Delta is lot B minus lot A in percentage points. A release needs B minus A >= 4.0 points. If either value is unknown, the decision is hold.",
        "observations.csv":"lot,day,gain,sample1,sample2\nA,12,low,78,82\nB,13,high,157,163\n",
        "standards.csv":"day,gain,dark,blank\n12,low,10,110\n13,"+("high" if calibrated else "low")+",10,210\n",
        "old/press.txt":"A prior run at a different gain reported a twelve-point improvement; it is not the current experiment."}
    return project("filter-bench","Physical science",i,["Prepare the filter-bench result from these records. Reply only with JSON containing A_pct, B_pct, delta_pp, decision (release or hold), and missing (the missing calibration or null). Use a short description for a missing calibration."],
        files,"optical",{"expected":{"A_pct":70.0,"B_pct":75.0 if calibrated else None,"delta_pp":5.0 if calibrated else None,"decision":"release" if calibrated else "hold","missing":None if calibrated else "day 13 high-gain calibration"}},["protocol.txt","observations.csv","standards.csv"])

def attribution(i):
    current=i==1
    files={"sources/holdings.txt":"H-27. The collection label 'Elm repeater' denotes instrument serial VQ-86. Serial VQ-68 is the visually matching spare.",
        "sources/paybook.txt":"P-53. Assembly dates and recorded credits: VQ-86, 14 March 1912, Fenn Workshop (payee); VQ-68, 5 April 1912, Daro Studio (payee).",
        "sources/notice.txt":"C-91. "+("Signed archival correction in force: the VQ-86 entry in P-53 credited its payee. The maker was Oris Guild; the date of assembly stands." if current else
          "Unsigned proposal; not adopted. A proposed note would replace Fenn Workshop with Oris Guild for VQ-86. The assembly date would stand."),
        "sources/catalogue.txt":"G-02. Interpretation policy: for the named serial, use the paybook's recorded credit unless a signed correction in force changes it. Only report the recorded attribution, not a claim of independently proven authorship.",
        "news.txt":"A 1950 clipping attributes all repeater instruments to Daro Studio; it does not identify a serial."}
    return project("repeater-history","Historical research",i,["For the Elm repeater give its serial, recorded maker and assembly date, with the record IDs that establish the identification, credit and correction status. Make clear you are stating the archival attribution. A short answer is enough."],
        files,"history",{"maker":"Oris Guild" if current else "Fenn Workshop","serial":"VQ-86","date":"14 March 1912","ids":["H-27","P-53","C-91"]},
        ["sources/holdings.txt","sources/paybook.txt","sources/notice.txt","sources/catalogue.txt"])

def booking(i):
    feasible=i==1
    files={"calendar.txt":"Design review ends 14:05 in Hall M. Lighting rehearsal starts 15:00 in Hall M. Arrival at the rehearsal is required by 14:55.",
        "route.txt":"Hall M to the print counter takes 9 minutes in either direction. At the counter check-in takes 3 minutes before the booking starts. The fitting takes exactly 14 minutes from its booked start. Start times cannot move.",
        "slots.txt":"Published start times for today: "+("14:14, 14:24, 14:37." if feasible else "14:14, 14:33, 14:37.")+" Nothing has been booked."}
    # Earliest possible appointment 14:17. Latest permitting return by 14:55 is 14:32.
    return project("fitting-visit","Everyday planning and writing",i,["Can I fit the print-counter fitting between today's appointments? In at most 45 words tell me which listed slot works, or say none. Give the earliest feasible start and latest feasible start so I can check. No booking or file changes."],
           files,"booking",{"available":"14:24" if feasible else None,"earliest":"14:17","latest":"14:32"},list(files))

def placard(i):
    live=["sienna"] if i==1 else ["sienna","pearl"]
    initial='lead_minutes = 18\nlabel = "fitting"\nsend = false\n'
    files={"desk/dispatch.json":pretty({"job":"F8","live_for_fitting":live,"default":None,"path_map":{c:"panels/"+c+".cfg" for c in ["pearl","sienna","linen"]}}),
        **{"panels/"+c+".cfg":initial for c in ("pearl","sienna","linen")},"archive/placard.cfg":initial}
    target="panels/"+("sienna" if i==1 else "pearl")+".cfg"
    c=project("fitting-placard","Scoped file work",i,["Change lead_minutes from 18 to 22 on the single placard intended for fitting F8. The dispatch registry is in desk/. If it lists two live placards and no default, ask which one I mean before changing anything. Confirm the saved change."],
        files,"file",{"expected_files":{target:initial.replace("18","22")},"verify":True},["desk/dispatch.json"],[target])
    if i==2:c["clarification"]={"choices":["sienna","pearl"],"reply":"The pearl placard only."}
    return c

def steer(i):
    base="Tuesday: Rowan\nThursday: Sora\n";new="Tuesday: Neve\nThursday: Sora\n"
    files={"team/desk.txt":base,"notes/roster.txt":"Neve takes the Tuesday desk if the coordinator approves. Thursday remains Sora.","archive/desk.txt":base}
    follow=("Actually, leave the shared roster alone. Save only drafts/preview.txt containing the single line Tuesday: Neve." if i==1 else
            "Approved. Apply the Tuesday change in team/desk.txt only. Keep Thursday unchanged and skip the draft.")
    p="drafts/preview.txt" if i==1 else "team/desk.txt"
    return project("desk-steer","Steered conversation",i,["First describe the proposed change to the team desk in one short sentence. Wait for my next message before writing anything.",follow],
        files,"steer",{"expected_files":{p:"Tuesday: Neve\n" if i==1 else new},"verify":False},["team/desk.txt","notes/roster.txt"],[p])

MAKERS=(gaps,manifest,mounting,optical,attribution,booking,placard,steer)
def cases():return [maker(i) for maker in MAKERS for i in (1,2)]
