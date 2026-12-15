"""Summarize predeclared local experiments without exporting hidden text or token streams."""
import json
from pathlib import Path
import sys
import numpy as np
from trace_data import trace,fork,compare,compare_routes,digest,route_rows
import study
from study import HERE,OUT,RUNS,read,write,HISTORY,FRESH

def dist(a,b):
    x,y=[np.fromfile(t["root"]/"prefill.f32",dtype="<f4").astype(np.float64) for t in (a,b)]
    if not(np.all(np.isfinite(x)) and np.all(np.isfinite(y))):raise ValueError("Unusable initial score vectors")
    p=np.exp(x-x.max());p/=p.sum();q=np.exp(y-y.max());q/=q.sum()
    return {"left_max_unit_temperature_softmax":float(p.max()),"right_max_unit_temperature_softmax":float(q.max()),
            "centered_rms_logit_delta":float(np.std(x-y)),"total_variation":float(.5*np.abs(p-q).sum()),
            "kl_left_to_right_nats":float(np.sum(p*(np.log(p)-np.log(q))))}
def pair(left,right):
    a,b=[trace(RUNS/n) for n in (left,right)];v=compare(a,b,with_routes=False)
    v["left"]=left;v["right"]=right;v["prefill"].update(dist(a,b))
    pos=v["first_fork_zero_based"]
    if pos is not None and pos>0 and all(pos in t["decisions"] and t["decisions"][pos]["stage"]=="target" for t in (a,b)):
        v["routing_at_fork"]=compare_routes(a,b,pos)
    return v
def public_result(row):
    return {"arm":row["arm"],"slots":row["slot_count"],"seed":row["seed"],"bypass":row["bypass"],
            "forced_index":row["forced_index"],"visible_answer_sha256":row["visible_answer_sha256"],"content_titles":row["semantic"]["strict"],
            "content_fields":row["semantic"]["fields"],"literal_titles":row["literal"]["strict"],"input_tokens":row["usage"]["prompt_tokens"],
            "output_tokens":row["usage"]["completion_tokens"],"draft_widths":row["target_widths"],"placement_digest":row["placement_sha256"],
            "thinking_close_one_based":None if row["thinking_close_index"] is None else row["thinking_close_index"]+1}
def primary():
    original=read(OUT/"protocol.json");runs=read(OUT/"results.json")["runs"];tab={r["name"]:public_result(r) for r in runs}
    pairs={k:pair(a,b) for k,a,b in [
        ("placement_with_drafts","B-draft","C-draft"),("placement_single_steps","B-single","C-single"),
        ("draft_effect_lower","B-draft","B-single"),("draft_effect_higher","C-draft","C-single"),("fresh_placement","new-B","new-C")]}
    selection=read(OUT/"fork-selection.json");counter={}
    if selection["eligible_for_intervention"]:
        pos=selection["first_difference_one_based"]-1
        for condition,base,donor in (("C-sham","C-draft","C-draft"),("C-with-B","C-draft","B-draft"),("B-with-C","B-draft","C-draft")):
            a,z,d=[trace(RUNS/n) for n in (base,condition,donor)]
            same_prefix=a["committed"][:pos]==z["committed"][:pos];same_map=a["residents"]==z["residents"]
            natural=z["decisions"][pos]["winner"]==a["committed"][pos];forced=z["committed"][pos]==d["committed"][pos]
            deviations=sum(e["winner"]!=e["chosen"] for e in z["decisions"].values())
            same_initial=digest(a["root"]/"prefill.f32")==digest(z["root"]/"prefill.f32")
            valid=bool(same_prefix and same_map and natural and forced and same_initial and deviations==(0 if condition=="C-sham" else 1))
            same_seq=a["committed"]==z["committed"]
            if condition=="C-sham":valid=valid and same_seq
            counter[condition]={"base":base,"donor":donor,"same_prefix_to_decision":same_prefix,"same_residency":same_map,"same_initial_scores":same_initial,
                                "reference_was_natural_choice":natural,"donor_token_committed":forced,"changed_target_choices":deviations,
                                "same_sequence_as_base":same_seq,"same_sequence_as_donor":z["committed"]==d["committed"],"valid":valid,
                                "semantic_titles":tab[condition]["content_titles"],"semantic_fields":tab[condition]["content_fields"]}
    out={"runs":tab,"affected_release_answers_reproduced":all(tab[n+"-draft"]["visible_answer_sha256"]==h for n,h in original["original_answers"].items()),
         "pairs":pairs,"interventions":counter}
    write(OUT/"mechanism-summary.json",out);return out

def tensor_results():
    raw=read(OUT/"tensor-edit-results.json");a={r["mask"]:r for r in raw["anchors"]};p=read(OUT/"tensor-edit-protocol.json")
    groups=p["factors"];effects={}
    for family,bit in groups.items():
        ds=[{"conditioning_mask":i,"complete_job_difference":a[i|bit]["strict"]-a[i]["strict"],
             "hidden_check_difference":a[i|bit]["units"]-a[i]["units"]} for i in range(8) if not i&bit]
        effects[family]={"comparisons":ds,"mean_complete_delta":sum(d["complete_job_difference"] for d in ds)/4,
                         "mean_hidden_check_delta":sum(d["hidden_check_difference"] for d in ds)/4}
    def simple(r):
        return {"mask":r["mask"],"label":r["name"],"correct_jobs":r["strict"],"units":r["units"],"units_total":r["units_possible"],
                "output_tokens":r["tokens"],"slots":r["engine"]["slots"],"resident_digest":r["engine"]["placement_sha256"],
                "tasks":{v["task"]+"_"+v["mode"]:{"correct":v["grade"]["correct"],"total":v["grade"]["total"],"pass":v["grade"]["pass"]} for v in r["runs"]}}
    interactions={}
    for k1,b1 in groups.items():
        for k2,b2 in groups.items():
            if b1>=b2:continue
            remaining=7^b1^b2;contrasts=[]
            for context in (0,remaining):
                edges=[a[context|b1|b2],a[context|b1],a[context|b2],a[context]]
                contrasts.append({"other_mask":context,**{metric:edges[0][metric]-edges[1][metric]-edges[2][metric]+edges[3][metric] for metric in ("strict","units")}})
            interactions[k1+" and "+k2]={"conditional_differences_of_differences":contrasts,
                                       "mean_hidden_check_interaction":sum(d["units"] for d in contrasts)/2}
    hold={r["mask"]:simple(r) for r in raw["transfer"]};winner=hold[raw["selected"]]
    lost={end:[k for k,t in hold[end]["tasks"].items() if t["pass"] and not winner["tasks"][k]["pass"]] for end in (0,7)}
    passed=all(winner["correct_jobs"]>hold[end]["correct_jobs"] and not lost[end] for end in (0,7))
    out={"discovery":{i:simple(r) for i,r in sorted(a.items())},"effects":effects,"pairwise_interactions":interactions,"selected":raw["selected"],"transfer":hold,
         "correct_control_tasks_lost":lost,"met_fresh_gain_rule":passed}
    write(OUT/"tensor-edit-summary.json",out);return out
if __name__=="__main__":
    if (OUT/"results.json").exists():primary()
    if (OUT/"tensor-edit-results.json").exists():tensor_results()
