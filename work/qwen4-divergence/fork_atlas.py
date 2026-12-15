"""Connect the static tensor inventory to the actual expert choices at the first observed fork."""
from pathlib import Path
import html
import json
from trace_data import trace,fork,route_rows
from study import OUT,RUNS,read,write

def build():
    names=("B-draft","C-draft");a,b=[trace(RUNS/n) for n in names]
    pos=fork(a,b);assert pos is not None and pos>0
    aa,bb=[route_rows(RUNS/n) for n in names]
    assert all(pos in t["decisions"] and t["decisions"][pos]["stage"]=="target" for t in (a,b))
    atlas={r["name"]:r for r in read(OUT/"tensor-atlas.json")["rows"]}
    layers=[]
    for il in range(40):
        x,y=aa[pos,il],bb[pos,il]
        for t,vals in ((a,x),(b,y)):
            resident=set(t["residents"][il]);assert all(flag==(e in resident) for e,flag,_ in vals)
        ma={e:v for e,*v in x};mb={e:v for e,*v in y};both=set(ma)&set(mb)
        n=f"blk.{il}.ffn_down_exps.weight"
        layers.append({"layer":il,"router":f"blk.{il}.ffn_gate_inp.weight","routed_output_tensor":n,"output_tensor_differs_from_stock":atlas[n]["differs_from_stock"],
              "overlap":len(both),"shared_ids_on_different_devices":sum(ma[e][0]!=mb[e][0] for e in both),
              "smaller_placement":[{"expert":i,"weight":w,"device":"GPU" if flag else "CPU"} for i,flag,w in x],
              "larger_placement":[{"expert":i,"weight":w,"device":"GPU" if flag else "CPU"} for i,flag,w in y]})
    obj={"prompt_tokens":a["start"]["prompt"],"output_position":pos+1,"absolute_prefix_tokens":a["start"]["prompt"]+pos,
         "scope":"Target-model router mailboxes for the input row that produced the next-token scores at the first different committed choice. CPU/GPU labels were checked against the full per-layer resident table. The stage uses no tail skipping.",
         "layers":layers};write(OUT/"routing-at-fork.json",obj)
    def badge(v):
        color="gpu" if v["device"]=="GPU" else "cpu"
        return f"<span class='{color}' title='Router weight {v['weight']:.6f}'>{v['expert']} <small>{v['device']}</small></span>"
    body=[]
    for r in layers:
        body.append(f"<tr id='layer-{r['layer']}'><th>{r['layer']}</th><td>"+("Changed" if r["output_tensor_differs_from_stock"] else "Matches stock")+
                    "</td><td>"+''.join(map(badge,r["smaller_placement"]))+"</td><td>"+''.join(map(badge,r["larger_placement"]))+
                    f"</td><td>{r['overlap']} / 8</td><td>{r['shared_ids_on_different_devices']}</td></tr>")
    document=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Expert routes at the first different choice</title>
    <style>body{{max-width:1250px;margin:30px auto;padding:0 20px 55px;color:#142c35;background:#f8faf9;font:16px/1.5 system-ui,sans-serif}}h1{{letter-spacing:-.04em}}p{{max-width:92ch}}a{{color:#07685e}}.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;background:white}}th,td{{border-bottom:1px solid #d4dfdd;padding:8px;text-align:left;font-size:14px}}thead{{background:#e4ede9}}td:nth-child(3),td:nth-child(4){{min-width:230px}}td span{{display:inline-block;padding:2px 4px;margin:2px;border-radius:3px;font-variant-numeric:tabular-nums}}td small{{font-size:9px}}.gpu{{background:#cee9e4;color:#104d44}}.cpu{{background:#eaf0f5;color:#24495b}}tr:target{{outline:2px solid #198879}}</style><main>
    <h1>Expert routes at output decision {pos+1}</h1><p>The same {a['start']['prompt']:,}-token ledger and the same first {pos} generated tokens reached two different winners. Each target-model layer selects eight experts. The table shows their rank order and which device executed each one. Hover over an expert for its router weight.</p>
    <p>Expert numbers are local to a layer. The displayed router weight is the coefficient assigned to an expert for this input. The “Changed” label describes the layer's stored output tensor in the separate stock comparison. Both placement runs here use identical abliterated weights. A causal claim about one expert would require its own intervention.</p>
    <p><a href="tensor-atlas.html">Search the stored tensors</a> · <a href="routing-at-fork.json">Download router weights and expert assignments</a></p><div class="scroll"><table><thead><tr><th>Layer</th><th>Output tensor</th><th>1,014 GPU slots</th><th>1,424 GPU slots</th><th>Shared IDs</th><th>Shared IDs on different devices</th></tr></thead><tbody>{''.join(body)}</tbody></table></div></main></html>"""
    (OUT/"routing-at-fork.html").write_text(document,encoding="utf8");print("Mapped 640 routing records for the shared-history decision",pos+1,flush=True)
if __name__=="__main__":build()
