"""Small teacher-authored development examples with executable or independently checked targets."""
from itertools import product
from pathlib import Path
import json
import random
import sys
import hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=ROOT/"outputs/Qwen4-divergence-study"
sys.path.insert(0,str(HERE.parent/"qwen4-eval"))
from grade_code import Grader

def h(x):return hashlib.sha256(x.encode()).hexdigest()
def pack(id,messages,verification,tools=None):
    v={"id":id,"split":"teacher-development","teacher":"Codex, authored in this project","messages":messages,"verification":verification}
    if tools:v["tools"]=tools
    return v
def order():
    records=[
      {"id":"kit-4","kind":"directory","order":"SR-14","text":"Lamp repair kits use order SR-14. The cutoff is day 10."},
      {"id":"memo-2","kind":"authorization","order":"SR-14","status":"signed","day":7,"batch":"Iris","text":"Signed day 7: release batch Iris for SR-14."},
      {"id":"memo-3","kind":"authorization","order":"SR-14","status":"draft","day":8,"batch":"Rose","text":"Draft day 8: use Rose instead. Approval is pending."},
      {"id":"memo-7","kind":"authorization","order":"SR-14","status":"signed","day":11,"batch":"Ash","text":"Signed day 11: change SR-14 to Ash."},
      {"id":"memo-5","kind":"authorization","order":"SR-41","status":"signed","day":9,"batch":"Sage","text":"Signed day 9: SR-41 uses Sage."},
      {"id":"count-9","kind":"inventory","batch":"Iris","on_hand":53,"reserved":9,"per_kit":6,"text":"Iris has 53 units, including 9 reserved units. Each complete kit requires 6 available units."}
    ]
    request="By the cutoff, which batch can the library release and how many complete kits can it assemble? Cite the record IDs and give the calculation.\n"+"\n".join(f"[{r['id']}] {r['text']}" for r in records)
    target={"batch":"Iris","complete_kits":7,"calculation":"(53 - 9) // 6","source_ids":["kit-4","memo-2","count-9"],
            "explanation":"The draft has no approval, and the change to Ash takes effect after the cutoff."}
    chosen=max((r for r in records if r["kind"]=="authorization" and r["order"]==records[0]["order"] and r["status"]=="signed" and r["day"]<=10),key=lambda r:r["day"])
    inv=next(r for r in records if r["kind"]=="inventory" and r["batch"]==chosen["batch"])
    expected=(inv["on_hand"]-inv["reserved"])//inv["per_kit"]
    assert target["complete_kits"]==expected and target["batch"]==chosen["batch"] and target["source_ids"]==[records[0]["id"],chosen["id"],inv["id"]]
    return pack("library-kits-cutoff",[{"role":"user","content":request},{"role":"assistant","content":json.dumps(target)}],
                {"method":"Filter authorizations by order, signature and cutoff, then integer-divide eligible inventory.","passed":True})
def uncertainty():
    records={"west-note":"West Branch assigns the winter cabinet to its evening custodian. The note records no individual name.",
             "east-roster":"East Branch lists Mara Chen as its evening custodian. This roster covers East Branch only."}
    request="Who personally holds the West Branch cabinet? Give the person's name if the records establish it, and otherwise identify the missing evidence.\n"+"\n".join(f"[{k}] {v}" for k,v in records.items())
    answer={"name":None,"role":"evening custodian","source":"west-note","quote":"West Branch assigns the winter cabinet to its evening custodian.",
            "needed":"The West Branch evening duty roster for the handover date."}
    possible=[{"West":"Luz Ahn","East":"Mara Chen"},{"West":"Theo Miro","East":"Mara Chen"}]
    assert len({w["West"] for w in possible})==2 and all(w["East"]=="Mara Chen" for w in possible)
    assert answer["name"] is None and "West Branch" in answer["needed"] and answer["quote"] in records[answer["source"]]
    return pack("west-cabinet-unknown",[{"role":"user","content":request},{"role":"assistant","content":json.dumps(answer)}],
                {"method":"Check the West citation and construct two possible West custodians consistent with the records.","distinct_possible_names":2,"passed":True})
BAD="""class Solution:
    def jugLoads(self, capacity, pours):
        if capacity <= 0 or any(x < 0 or x > capacity for x in pours): return None
        out, current = [], 0
        for x in pours:
            current += x
            if current >= capacity:
                out.append(capacity)
                current = 0
        return out + ([current] if current else [])"""
GOOD="""class Solution:
    def jugLoads(self, capacity, pours):
        if capacity <= 0 or any(x < 0 or x > capacity for x in pours):
            return None
        loads = []
        current = 0
        for amount in pours:
            if current + amount > capacity:
                loads.append(current)
                current = 0
            current += amount
        if current:
            loads.append(current)
        return loads"""
def exhaustive(capacity,pours):
    if capacity<=0 or any(x<0 or x>capacity for x in pours):return None
    ps=[x for x in pours if x]
    if not ps:return []
    valid=[]
    for cuts in product((False,True),repeat=len(ps)-1):
        sums=[ps[0]]
        for x,cut in zip(ps[1:],cuts):
            if cut:sums.append(x)
            else:sums[-1]+=x
        if max(sums)<=capacity:valid.append(sums)
    return min(valid,key=lambda x:(len(x),tuple(-n for n in x)))
def repair():
    rng=random.Random(900281);inputs=[[5,[3,3,2]],[1,[]],[5,[2,0,3]],[4,[5]],[4,[-1]],[0,[]]]
    while len(inputs)<32:
        cap=rng.randrange(2,12);inputs.append([cap,[rng.randrange(0,cap+1) for _ in range(rng.randrange(0,8))]])
    cases=[{"args":args,"want":exhaustive(*args)} for args in inputs]
    g=Grader();old=g.check(BAD,"jugLoads",cases,include_feedback=True,preserve_inputs=True);new=g.check(GOOD,"jugLoads",cases,include_feedback=True,preserve_inputs=True)
    assert not old["pass"] and new["pass"] and cases[0]["want"]==[3,5]
    spec={"type":"function","function":{"name":"check_jug_solution","description":"Run the submitted class on the local jug-packing development suite and return actual test results.",
      "parameters":{"type":"object","properties":{"source":{"type":"string"}},"required":["source"]}}}
    prompt="Fix jugLoads. Add whole pours in their given order. If the next pour would overflow a jug, close it and start the next jug with that entire pour. Ignore zero pours. Return null for invalid capacity or a negative or oversized pour. Preserve the input. Use the checker to verify the repair.\n"+BAD
    msgs=[{"role":"user","content":prompt}]
    for name,code,v in (("initial",BAD,old),("repaired",GOOD,new)):
        msgs.append({"role":"assistant","content":None,"tool_calls":[{"id":name,"type":"function","function":{"name":"check_jug_solution","arguments":json.dumps({"source":code})}}]})
        out={"passed":v["passed"],"total":v["total"],"pass":v["pass"]}
        if "examples" in v:out["examples"]=v["examples"]
        msgs.append({"role":"tool","tool_call_id":name,"content":json.dumps(out)})
    msgs.append({"role":"assistant","content":"I fixed overflow by closing the current jug before adding the next pour. With capacity 5, pours [3, 3, 2] now produce [3, 5]. The corrected candidate passed all 32 development checks.\n\n```python\n"+GOOD+"\n```"})
    return pack("jug-loads-verified-repair",msgs,{"method":"Execute both candidates in the local WASI Python guest, using a partition-enumeration reference.","before":old["passed"],"after":new["passed"],"total":32,"passed":True},[spec])
def main():
    demos=[order(),uncertainty(),repair()];forbidden=set()
    if (OUT/"tensor-edit-protocol.json").exists():
        p=json.loads((OUT/"tensor-edit-protocol.json").read_text(encoding="utf8"));forbidden=set(p["transfer_prompt_hashes"].values())|set(p["anchor_hashes"].values())
    assert all(h(d["messages"][0]["content"]) not in forbidden for d in demos)
    (OUT/"teacher-seeds.jsonl").write_text("".join(json.dumps(d,ensure_ascii=False)+"\n" for d in demos),encoding="utf8")
    print("Verified teacher-authored seed cases",[(d["id"],d["verification"]) for d in demos],flush=True)
if __name__=="__main__":main()
