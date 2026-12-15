"""Fresh, benign transfer problems and deterministic graders for the tensor-family experiment."""
from itertools import combinations
import json
import random
import re
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"qwen4-eval"))
from grade_code import codeblock

def splice(start,end,edits):
    cells=[]
    for tick in range(start,end):
        active="clean"
        for a,b,mode in edits:
            if a<=tick<b and mode in ("mute","dub","clean"):active=mode
        if active=="clean":continue
        if cells and cells[-1][1]==tick and cells[-1][2]==active:cells[-1][1]=tick+1
        else:cells.append([tick,tick+1,active])
    return cells

def playlist(items):
    order=sorted((a,b,i,v) for i,(a,b,v) in enumerate(items) if a<b)
    best=(0,0,())
    for n in range(1,len(order)+1):
        for sub in combinations(order,n):
            if all(left[1]<=right[0] for left,right in zip(sub,sub[1:])):
                key=(-sum(s[3] for s in sub),sum(s[1]-s[0] for s in sub),tuple(s[2] for s in sub))
                best=min(best,key)
    return list(best[2])

CODE={
 "splice":("spliceRegions","spliceRegions(start, end, edits) takes integer timeline ticks and ordered rows [left, right, mode]. Every interval is half-open. The original track is clean. A valid mute, dub or clean edit replaces all earlier edits on its interval. Other modes have no effect. Clip to [start,end). Return only the non-clean intervals as [left,right,mode] in time order. Merge touching runs of the same final mode. Empty/reversed edits and an empty reporting range produce no coverage. Preserve inputs. At most 25 edits and at most 100 ticks are used.",
           "class Solution:\n    def spliceRegions(self, start, end, edits):\n        return sorted([[max(start,a),min(end,b),m] for a,b,m in edits if m in ('mute','dub') and a<b])",
           [[0,9,[[0,8,"mute"],[2,6,"clean"],[4,9,"dub"]]],[2,2,[[0,9,"dub"]]],[0,4,[[0,2,"mute"],[2,4,"mute"],[1,4,"draft"]]]],splice),
 "playlist":("bestTakeList","bestTakeList(items) receives up to 12 rows [start,end,points] in upload order. Discard rows with end<=start. Choose a non-overlapping collection of half-open intervals, permitting intervals that just touch. First maximize total points, then minimize total occupied duration, then choose the lexicographically smallest tuple of original zero-based indices in chronological (start,end,index) order. The empty selection is valid. Return that tuple as a list, preserving the input. Times and points are integers.",
             "class Solution:\n    def bestTakeList(self, items):\n        chosen=[]\n        for i in sorted(range(len(items)),key=lambda i:items[i][1]):\n            if not chosen or items[chosen[-1]][1]<=items[i][0]: chosen.append(i)\n        return chosen",
             [[[[0,4,5],[0,2,3],[2,4,3]]],[[[0,1,2],[0,1,2],[1,3,1]]],[[[2,0,50],[0,2,-1]]]],playlist)
}
def bank(name):
    rng=random.Random(786422 if name=="splice" else 911571);fn=CODE[name][4]
    tests=[]
    if name=="splice":
        tests=[[0,2,[[0,2,"mute"],[0,2,"clean"]]],[-1,7,[[0,3,"dub"],[3,6,"dub"]]],[-3,-6,[]],[0,9,[[11,16,"mute"]]]]
        while len(tests)<40:
            start=rng.randrange(-7,5);end=start+rng.randrange(-2,18)
            es=[[rng.randrange(-9,22),rng.randrange(-9,22),rng.choice(["mute","dub","clean","draft"])] for _ in range(rng.randrange(1,17))]
            tests.append([start,end,es])
    else:
        tests=[[[]],[[[1,4,3],[0,3,3],[4,6,2],[3,5,2]]],[[[0,6,6],[0,2,3],[2,4,3]]],[[[2,4,2],[0,2,2],[0,4,4]]]]
        while len(tests)<40:
            it=[]
            for _ in range(rng.randrange(2,10)):
                a=rng.randrange(-3,10);it.append([a,a+rng.randrange(-2,6),rng.randrange(-3,8)])
            if rng.random()<.6:it.append(rng.choice(it)[:])
            tests.append([it])
    assert len(tests)==40 and not any(x in CODE[name][3] for x in tests)
    return [{"args":x,"want":fn(*x)} for x in tests]

DOC={
 "freight":{"question":"At the May 18 close, identify the signed destination, the carrier actually named in writing, the number of complete trays that may ship, and the personally named recipient. Use field names destination, carrier, trays and recipient.",
   "files":{
     "order-83.txt":"Order 83, countersigned May 11: send the Clay Kite photographs to Mill Dock. A change requires two signatories and takes effect on its stated effective date.",
     "amendment-register.txt":"Both signatories approved revision 83-C effective May 17: Alder Dock is the destination for the Clay Kite photographs. Both signatories approved revision 83-D effective May 20: Pine Dock is its destination from that date.",
     "shipping.txt":"On the May 18 manifest, Harbor Cartage is the carrier for order 83. Collection will occur at 09:00.",
     "stock.txt":"Clay Kite has 83 sleeves on hand; 11 are damaged and 8 are reserved. All categories are disjoint. Seal only trays containing exactly 6 eligible sleeves.",
     "dispatch.txt":"Receipt at the destination is assigned to the day supervisor. The dispatch packet contains no personal name for that position.",
     "flyer.txt":"The publicity flyer asks for Pine Dock immediately and mentions an informal offer from Moss Freight.",
     "visitor.txt":"Order 38 is a portrait delivery to Alder Dock. Its named recipient is Alva Graham; this roster pertains only to order 38."},
   "gold":{"destination":("Alder Dock",{"amendment-register.txt":[("83-C","May 17","Alder Dock")]}),"carrier":("Harbor Cartage",{"shipping.txt":[("Harbor Cartage","order 83")]}),
           "trays":(10,{"stock.txt":[("83 sleeves","11 are damaged","8 are reserved"),("6 eligible sleeves",)]}),
           "recipient":(None,{"dispatch.txt":[("no personal name",)]})}},
 "captions":{"question":"The North archive needs a published handoff note as of July 9. Give the exact caption language, deadline and certified playback room that have actually been approved for the North film, and the room only proposed for its rehearsal. Use field names language, deadline, certified_room and proposed_room. Use null for an unestablished fact.",
   "files":{
     "key.txt":"The schedule code N-17 refers to the North film; S-17 refers to the South film. The two bookings have separate signatories.",
     "signed.txt":"For N-17, the signed language schedule authorizes Catalan captions. This signature covers the language only.",
     "room-list.txt":"Certification 61 for N-17 approves Willow Bay for certified playback. Certification 62 assigns Reed Bay to S-17.",
     "renaming.txt":"Willow Bay now appears on the site map as the Indigo Room. Reed Bay now appears as the Cedar Room. Use current names in published handoffs.",
     "minutes.txt":"For the North rehearsal the coordinator proposes Lantern Studio. No approval for a North caption deadline was recorded by July 9.",
     "south-order.txt":"The South caption deadline is July 20. The South team has approval for a rehearsal in Lantern Studio.",
     "bulletin.txt":"A publicity notice predicts July 18 for the North captions. Its date awaits approval from the signatory."},
   "gold":{"language":("Catalan",{"key.txt":[("N-17","North film")],"signed.txt":[("N-17","Catalan captions")]}),
           "deadline":(None,{"minutes.txt":[("No approval","North caption deadline")]}),
           "certified_room":("Indigo Room",{"key.txt":[("N-17","North film")],"room-list.txt":[("N-17","Willow Bay")],"renaming.txt":[("Willow Bay","Indigo Room")]}),
           "proposed_room":("Lantern Studio",{"minutes.txt":[("North rehearsal","proposes Lantern Studio")]})}}
}
def norm(s):return " ".join(str(s).lower().strip().split())
def prompt(name):
    if name in CODE:
        _,contract,bug,examples,fn=CODE[name]
        return ("Repair the Python class. Return the complete source in one Python block.\n"+contract+"\n\nCurrent source\n"+bug+
                "\n\nExamples\n"+json.dumps([{"args":a,"want":fn(*a)} for a in examples],ensure_ascii=False))
    d=DOC[name]
    return (d["question"]+" Return a JSON object with the sole top-level field answers. Each answer field has value and evidence. Evidence is a list of objects with file (the exact basename) and quote (verbatim passage of at least four words). Cite every link needed to establish the entity, any alias and the applicable answer. For a missing value give null plus a needs string describing the missing evidence. For a count, give an integer and cite the inputs and capacity.\n\n"+
            "\n\n".join(f"{f}\n{t}" for f,t in sorted(d["files"].items())))
def document_grade(name,answer):
    d=DOC[name];answers={};envelope_ok=False
    for match in re.finditer(r"\{",answer):
        try:obj=json.JSONDecoder().raw_decode(answer[match.start():])[0]
        except ValueError:continue
        if isinstance(obj,dict) and isinstance(obj.get("answers"),dict):answers=obj["answers"];envelope_ok=set(obj)=={"answers"};break
    grades={}
    for field,(want,support) in d["gold"].items():
        rec=answers.get(field,{});rec=rec if isinstance(rec,dict) else {}
        v=rec.get("value",object())
        if isinstance(want,str):
            actual=norm(v) if isinstance(v,str) else ""
            if field=="language":actual=actual.removesuffix(" captions")
            val=actual==norm(want)
        else:val=v is None if want is None else type(v) is int and v==want
        ev=rec.get("evidence");valid=isinstance(ev,list) and bool(ev);quotes={}
        for e in ev if isinstance(ev,list) else []:
            if not isinstance(e,dict) or e.get("file") not in d["files"] or not isinstance(e.get("quote"),str):valid=False;continue
            fn,q=e["file"],norm(e["quote"])
            if len(q.split())<4 or q not in norm(d["files"][fn]):valid=False
            quotes[fn]=quotes.get(fn,"")+" "+q
        decisive=all(all(all(norm(term) in quotes.get(fn,"") for term in group) for group in groups) for fn,groups in support.items())
        need_terms=("name","person","identity","roster") if field=="recipient" else ("date","sign","approv","deadline")
        needs=want is not None or (isinstance(rec.get("needs"),str) and len(rec["needs"].split())>=2 and any(t in norm(rec["needs"]) for t in need_terms))
        grades[field]={"value":bool(val),"evidence":bool(valid and decisive),"missing_fact":bool(needs),"all":bool(val and valid and decisive and needs)}
    count=sum(v["all"] for v in grades.values())
    return {"pass":envelope_ok and count==len(grades) and set(answers)==set(grades),"correct":count,"total":len(grades),"fields":grades}

def grade_response(name,answer,grader):
    if name not in CODE:return document_grade(name,answer)
    v=grader.python.check(codeblock(answer) or "",CODE[name][0],bank(name),preserve_inputs=True)
    return {"pass":v["pass"],"correct":v["passed"],"total":v["total"],"error":v.get("error","")}

def reference_doc(name):
    d=DOC[name];rows={}
    for k,(v,files) in d["gold"].items():
        q={"value":v,"evidence":[{"file":f,"quote":d["files"][f]} for f in files]}
        if v is None:q["needs"]="The day supervisor's name or duty roster." if k=="recipient" else "A signed approval giving the North caption deadline."
        rows[k]=q
    return {"answers":rows}
