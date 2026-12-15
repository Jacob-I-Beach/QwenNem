"""Prepare disagreement-only packets without unblinding the independent referee."""
import sys
from common import HERE,get,put
G=HERE/"grading"
def go(wave):
    source={x["response_id"]:x for x in get(G/f"wave-{wave}.json")}
    vals=[]
    for who in ("a","b"):
        rows=get(G/f"reviewer-{who}-{wave}.json")
        if isinstance(rows,dict):rows=rows.get("grades",rows.get("rows",[]))
        assert {r["response_id"] for r in rows}==set(source)
        vals.append({r["response_id"]:r for r in rows})
    disputes=[]
    for i,x in source.items():
        a,b=(v[i] for v in vals)
        if any(a.get(k)!=b.get(k) for k in ("substantive","delivery","linked_note")):
            disputes.append({**x,"review_1":a,"review_2":b})
    put(G/f"blind-disputes-{wave}.json",disputes)
    print("Wave",wave,"disagreements",len(disputes))

if __name__=="__main__":go(int(sys.argv[1]))
