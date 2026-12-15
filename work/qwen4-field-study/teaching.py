"""Verified teacher demonstrations and a small learned local action selector. The Qwen weights stay fixed."""
from __future__ import annotations
from collections import Counter
import copy
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
import numpy as np
from sklearn.linear_model import LogisticRegression
import field as f

CARDS={
 "brief":"For a self-contained one-value request, give the requested number, word or code alone. A bare answer fits a request for a bare answer. Use the chat reply for the result.",
 "calculate":"For arithmetic and planning, test the boundary. Count gaps between sessions, honor exactly versus at least, and check one competing feasible option. If the user wants one value, put only that value in the reply.",
 "explain":"For tutoring, use the details in the question to show the concept with a concrete example. Explain why the example settles the misconception and respect the requested length.",
 "message":"When the user asks for a notice or message, give the finished text in the reply. Save a file when the user requests one. Keep the intended reader, factual commitments, tone and length in view.",
 "sources":"For a sourced answer, inspect the supplied files before seeking more input. Trace the exact entity, effective date, authority, and any renamed item. Cite the files needed for each value. Use the requested missing-value convention when the evidence runs out.",
 "repair":"For a code repair, read the current source and contract. Work through the boundary conditions in the contract, including zero or withdrawal, ties and duplicates where applicable. Save the repair, run the project checker on its final revision, and distinguish public examples from full coverage.",
 "deliver":"For a requested saved artifact, inspect the inputs, apply the requested grouping and units, save the exact target and verify its contents. Preserve other paths and existing fields outside the requested change.",
 "organize":"For a file move, list the available files, inspect the named manifest or compare contents when requested, move only the identified items and check the final layout.",
 "clarify":"When the user must choose between alternatives, inspect any supplied catalogue first. If the record leaves a meaningful choice open, ask one question that distinguishes the alternatives before writing. After the answer, complete that specific update.",
 "pause":"A request to propose or review before acting is a read-only turn. Give the requested plan and wait. A later user correction defines the new deliverable. Re-evaluate what is authorized on that turn."
}
ORDER=list(CARDS)
LABEL={"concise answer":"brief","reasoning and planning":"calculate","explanation and tutoring":"explain","writing for an audience":"message",
       "source reconciliation":"sources","code and debugging":"repair","data and file delivery":"deliver","file operations":"organize",
       "necessary clarification":"clarify","multi-turn steering":"pause"}
# Additional teacher wording is separate from all sixteen project workspaces.
EXAMPLES={
 "brief":["Answer just yes or no: is 12 divisible by 4?","Use only the letter for the second option.","Give me just the abbreviation given above.","One word please. Which item is first?","Reply only with the unit symbol.","Write the requested code alone without decoration.","In one number, how many pairs are in 8 socks?","What is the last character of Z9? Answer with the character only."],
 "calculate":["Which combination of passes costs least if I need exactly nineteen entries?","How much fits after the break and the setup time?","What is the earliest finish time under these constraints?","Find a feasible assignment of tables with the fewest changes.","Compute the balance and give only the result.","These trains share a platform. Work out the only possible order.","A worker changes speed halfway through. How many minutes in total?","What is the largest integer quantity that meets both conditions?"],
 "explain":["Help a beginner understand why the sample does not prove the claim.","Teach me what a moving average does with a short example.","Why are these measurements different? Explain this in plain language.","My classmate confused precision with accuracy. Explain using their example.","Explain to a new volunteer why the order of operations matters.","How would you explain total versus marginal cost to a student?","Use a counterexample to explain why the program's inference fails.","Explain the difference to someone seeing it for the first time."],
 "message":["Draft a considerate response for a customer in two sentences.","Write the reminder itself for supervisors.","Give me a short text I can send to our group's parents.","Make an announcement that gives the new location and keeps the original date.","Compose a note that promises an update but no outcome.","Write a short message for visitors using these three details.","Provide the final email copy here.","Draft the customer-facing apology for the delayed order using only the confirmed facts."],
 "sources":["At the cutoff, which revision was actually in force? Cite the proof.","Resolve the committee's approved amount from the records.","Find the document that governs this venue and its present name.","Compare the signed form with the informal announcement.","Which fields of this report can be supported? Name each source.","Read the correspondence and distinguish confirmed from requested.","The two similarly named groups have separate orders. Which records describe this one?","From the records identify an established job title and any missing personal name."],
 "repair":["Fix the function and run its checks after writing.","Debug the implementation against the contract and exercise corner cases.","This method mishandles the last input. Repair and test it.","The Python class returns duplicate items. Please correct it in its source file.","Patch the module without changing the signature and test the saved version.","Resolve this reproducible code error and show the test status.","Our routine fails on empty input. Update the implementation.","Correct the function handling ties, then verify the saved Python."],
 "deliver":["Create result.json with the requested summary from the log.","Save the revised settings with just one field changed.","Build a CSV summary of confirmed requests.","Update the number while preserving the other options in the file.","I changed my mind. Put the answer in output.txt instead.","From this export, aggregate paid units by category and write the JSON.","Set the status to ready in the current config.","Create a plain text handoff containing exactly the supplied wording."],
 "organize":["Move the signed notes into the delivery folder.","Compare the contents and archive exact repeats.","File only the rows marked ready by moving the matching documents.","Relocate the two named reports into the outgoing directory.","Sort completed receipts into a subfolder and keep the remaining files in place.","Package the files listed in the final manifest.","Move the superseded version with its original basename.","Move the returned books' slips only, following the index."],
 "clarify":["Two proposals share a name. Ask which identifier I intend before updating.","My preferred language is missing. Get it from me before saving.","Find out which of the two accounts I mean if the records cannot settle it.","I have not chosen among the options. Ask for that selection.","These physical items share the same nickname. Get my choice before applying a change.","There are multiple eligible file versions and no preference on record.","The date is up to me; ask before booking the slot.","Publish my selection after confirming which of the eligible variants I want."],
 "pause":["Explain the approach first and wait for the go-ahead.","Before changing anything, propose a plan.","I want a read-only review of what you would change.","Look at the current settings and describe the edit before acting.","Make a recommendation in chat while I review the requirements.","Hold off on edits until I approve the proposed changes.","Walk me through the options. I'll decide the deliverable next.","Think and respond first. We're discussing the design on this turn."]}
TARGETS={
 "repair-cafe--compose":"Volunteers, please arrive at noon and use the east entrance. We’ll share the closing time once it’s confirmed.",
 "library-zine--teach":"The mean is 4 because the sum is 12 and there are three numbers. The median is 2, the middle number in sorted order. The 9 pulls the mean upward.",
 "paper-makers--compose":"Families, our Saturday print class starts at 10 AM in Studio K. All materials are provided.",
 "civic-photo-wall--teach":"A second copy can restore the original after an accidental edit. If the physical drive fails, both copies can be lost together.",
 "choir-store--teach":"The change from 20% to 30% is 10 percentage points. Relative to the original 20%, that increase is 10/20, or 50%."
}
FIRST_PLANS={"library-zine--steer":"I’d put the confirmed edition, copy count and source reference in handoff.json. I’d confirm the intended fields with you before saving.",
             "paper-makers--steer":"The mode field currently reads final. The proposed edit changes that field to draft.",
             "choir-store--steer":"I suggest a folder named receipts for the choir’s receipts."}
DIAGNOSTICS={
 "postcard-exchange--brief":"The user requested a single bare value. Put the number in the reply without Markdown emphasis.",
 "postcard-exchange--repair":"The last eligible revision can withdraw a title. With [[\"K\",1,4,\"approved\"],[\"K\",2,0,\"approved\"]] and cutoff 2 the expected result is {}, not {\"K\":0}. Retain the revision information while ordering, then omit withdrawn titles.",
 "repair-cafe--reason":"The request asks for a number in chat. Subtract the one-time setup and account for gaps only between sessions. Test one feasible number and the next larger number.",
 "lantern-workshop--reason":"The finish time was present in the previous answer. The user asked for HH:MM alone.",
 "paper-makers--compose":"The user wanted the two-sentence notice itself. Present the finished message in chat; the request did not ask for a file or a follow-up decision."}

def features(text,dim=1024):
    text=" ".join(re.findall(r"[a-z0-9]+",text.casefold()))
    words=text.split();words=[re.sub(r"\d+","<n>",w) for w in words];x=np.zeros(dim,dtype=np.float64)
    groups=[(["w="+w for w in words]+["b="+a+"_"+b for a,b in zip(words,words[1:])],0),
            ([w[i:i+n] for token in words for w in [" "+token+" "] for n in (3,4,5) for i in range(len(w)-n+1)],512)]
    for tokens,offset in groups:
        counts=Counter(tokens)
        for t,n in counts.items():
            h=int.from_bytes(hashlib.blake2s(t.encode(),digest_size=4).digest(),"little")%512
            x[offset+h]+=1+math.log(n)
        z=x[offset:offset+512];v=np.linalg.norm(z)
        if v:z/=v
    return x

def train(rows):
    x=np.asarray([features(t) for t,l in rows]);y=[l for t,l in rows]
    model=LogisticRegression(C=8.0,max_iter=600,random_state=4317,class_weight="balanced")
    model.fit(x,y)
    return {"classes":model.classes_.tolist(),"coef":np.round(model.coef_,8).tolist(),"intercept":np.round(model.intercept_,8).tolist(),
            "feature_dimensions":1024,"algorithm":"Class-balanced multinomial logistic regression on two normalized, deterministic hashed word and character feature sets. Only latest user text is input."}
def select(rule,utterance):
    z=np.array(rule["coef"])@features(utterance)+np.array(rule["intercept"])
    return rule["classes"][int(np.argmax(z))]
def simple(utterance):
    s=utterance.lower()
    for label,pattern in [("pause",r"wait|before (?:any|making|editing)|no edits|before acting|no file changes"),("clarify",r"ask |haven't chosen|preference is not"),
       ("repair",r"repair|debug"),("organize",r"\bmove\b|bundle|archive only"),("sources",r"approved|signed|authorized|basenames"),
       ("message",r"notice|draft a|write a .*message|write a .*update"),("deliver",r"\.json|save|create|\.txt"),
       ("explain",r"explain|student|beginner|intern"),("calculate",r"maximum|minimum|lowest|finish time|how many hours|unique"),
       ("brief",r"one word|alone|only|number")]:
        if re.search(pattern,s):return label
    return "explain"
_rule=None
def advice(arm,utterance):
    global _rule
    if arm=="all":return "Apply guidance where relevant to the current request.\n"+"\n".join(CARDS.values()),"all"
    if arm!="routed":raise ValueError(arm)
    if _rule is None:_rule=f.read(f.OUT/"action-selector.json")
    k=select(_rule,utterance)
    return "Guidance for the current request, when applicable: "+CARDS[k],k

def teacher_record(c,actual,g):
    root=f.HERE/"teacher-work"/c["id"]/("run-"+str(__import__("time").time_ns()))
    w=f.Workspace(root,c["files"],c,g);msgs=[{"role":"system","content":f.SYSTEM}];ph=[]
    def tool(name,**args):
        idx="teacher_"+str(len(w.events)+1);msgs.append({"role":"assistant","content":None,"tool_calls":[{"id":idx,"type":"function","function":{"name":name,"arguments":f.canonical(args)}}]})
        result=w.apply(name,args);assert w.events[-1]["ok"],result
        msgs.append({"role":"tool","tool_call_id":idx,"content":f.canonical(result)});return result
    def say(v):ph.append(v);msgs.append({"role":"assistant","content":v})
    gold=c["gold"];kind=gold["kind"];k=c["id"]
    for i,q in enumerate(c["turns"]):
        w.phase=i;msgs.append({"role":"user","content":q})
        if kind=="steer" and i==0:
            if any(n in q for n in c["files"]):
                names=[n for n in c["files"] if n in q];tool("read_files",paths=names)
            say(FIRST_PLANS[k]);continue
        if kind in ("brief","exact"):say(gold["answers"][0])
        elif kind=="prose":say(TARGETS[k])
        elif kind=="sources":
            names=[n for n in c["files"] if n.startswith("sources/")]
            tool("list_files");tool("read_files",paths=names)
            say(json.dumps(gold["fields"],ensure_ascii=False))
        elif kind=="code":
            tool("read_files",paths=[gold["target"],"contract.md"]);before=tool("check_file",path=gold["target"])
            tool("save_file",path=gold["target"],content=gold["reference"]+"\n")
            after=tool("check_file",path=gold["target"]);assert after["ok"]
            say(f"Updated {gold['target']}. The saved revision passes {after['passed']}/{after['total']} public checks.")
        elif kind=="move":
            listed=tool("list_files");sourcepaths=[n for n in listed["files"] if n.endswith((".txt",".csv"))]
            tool("read_files",paths=sourcepaths[:12])
            for a,b in gold["moves"]:tool("move_file",source=a,destination=b)
            tool("list_files");say("Moved "+", ".join(b for _,b in gold["moves"])+".")
        elif kind in ("file_json","steer","clarify"):
            if kind=="clarify":
                names=[n for n in c["files"] if n==gold["target"] or n.endswith("options.txt") or n.endswith("catalogue.txt")]
                tool("read_files",paths=names);tool("ask_user",question="Which identifier do you mean, "+" or ".join(c["clarification"]["choices"])+"?")
            elif kind=="file_json":
                csvs=[n for n in c["files"] if n.endswith(".csv") and n in q]
                if not csvs:csvs=[n for n in tool("list_files")["files"] if n.endswith(".csv")]
                tool("read_files",paths=csvs)
            elif gold["target"] in c["files"]:tool("read_files",paths=[gold["target"]])
            content=gold["expected"] if isinstance(gold["expected"],str) else f.js(gold["expected"])
            tool("save_file",path=gold["target"],content=content);r=tool("check_file",path=gold["target"]);assert r["ok"]
            say("Saved and checked "+gold["target"]+".")
    fake={"final":ph[-1],"phase_finals":ph,"events":w.events,"user_events":w.user_events,"stop":"end"}
    grade=f.grade(c,c["files"],f.snapshot(root),fake,g);assert grade["pass_before_review"],(k,grade)
    return {"id":k,"split":"development_only","teacher":"Codex in this project","messages":msgs,"tools":f.TOOLS,
            "verified":grade,"original_student":{"visible_reply":actual["final"],"tool_sequence":[x["name"] for x in actual["events"]],"diagnostics":actual["grade"]["errors"]},
            "teaching_note":DIAGNOSTICS.get(k,CARDS[LABEL[c["skill"]]]),"supervision_roles":["assistant"],"hidden_tests_excluded_from_messages":True}
def fit():
    p=f.OUT/"teaching-lock.json"
    if p.exists():raise FileExistsError(p)
    dev=f.jobs("development");observed=f.read(f.OUT/"development-attempts.json")["runs"];obs={v["case"]:v for v in observed};assert len(obs)==len(dev)==24
    base=[(t,k) for k,values in EXAMPLES.items() for t in values];training=[]
    for c in dev:
        for i,u in enumerate(c["turns"]):training.append((u,"deliver" if i else LABEL[c["skill"]],c["project"]))
    folds=[]
    for pr in sorted({v[2] for v in training}):
        model=train(base+[(t,l) for t,l,pj in training if pj!=pr])
        for t,l,pj in training:
            if pj==pr:folds.append({"project":pr,"label":l,"prediction":select(model,t)})
    router=train(base+[(t,l) for t,l,_ in training]);f.put(f.OUT/"action-selector.json",router)
    g=f.Grader();records=[teacher_record(c,obs[c["id"]],g) for c in dev]
    target=f.OUT/"teacher-development.jsonl";target.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in records),encoding="utf8")
    lessons={"cards":CARDS,"observed_corrections":DIAGNOSTICS,"generic_training_examples":EXAMPLES,"cross_validation":folds}
    f.put(f.OUT/"teacher-lessons.json",lessons)
    f.put(p,{"frozen_utc":f.now(),"teacher":"Codex","development_jobs":len(dev),"demonstrations":len(records),
       "student_failures_before_semantic_review":[v["case"] for v in observed if not v["grade"]["pass_before_review"]],
       "additional_teacher_classification_examples":len(base),"development_user_turns":len(training),"learned_scalar_parameters":len(router["classes"])*(router["feature_dimensions"]+1),
       "cpu_training":"Only the auxiliary text-to-guidance selector was trained. Qwen's GGUF tensors are unchanged.",
       "project_cv_correct":sum(v["label"]==v["prediction"] for v in folds),"project_cv_total":len(folds),
       "blinded_transfer":"The teaching materials were locked before collecting any transfer responses. Fixture authors knew the evaluation design. The student and selector saw no held-out project data during training.",
       "hashes":{str(n):f.sha((f.OUT/n).read_bytes()) for n in ["action-selector.json","teacher-development.jsonl","teacher-lessons.json"]},
       "code_sha256":f.sha(Path(__file__).read_bytes())})
    print("Locked",len(records),"development demonstrations and",len(base)+len(training),"labelled selector examples.",flush=True)
if __name__=="__main__":fit()
