"""Run two matched student repairs on an independently checked ordinary SWE-Gym regression."""
from pathlib import Path
import json
import study as st

def run():
    folder=st.HERE/"swe-regression";challenge=folder/"challenge.json"
    if not challenge.exists():
        status=folder/"status.json"
        if not status.exists():raise RuntimeError("Independent code challenge is still being prepared.")
        st.put(st.OUT/"public-code-regression.json",{"status":"unavailable","reason":st.get(status),"utc":st.now()})
        return
    d=st.get(challenge)
    g=st.previous.Grader();total=d["public"]+d["hidden"]
    assert not {st.agent.canonical(x["args"]) for x in d["public"]}&{st.agent.canonical(x["args"]) for x in d["hidden"]}
    def test(code,examples):return g.check(code,d["method"],examples,preserve_inputs=False)
    starter=test(d["starter"],total);ref=test(d["reference"],total)
    assert ref["pass"] and not starter["pass"] and len(d["hidden"])>=2,(starter,ref)
    # A mutation contract is required in the student task if existing inputs are checked for mutation.
    for x in (d["public"],d["hidden"]):
        assert g.check(d["reference"],d["method"],x,preserve_inputs=True)["pass"]
    lock=st.OUT/"public-code-lock.json"
    if not lock.exists():
        st.put(lock,{"utc":st.now(),"source_id":d["source_id"],"source_url":d["source_url"],"scope":d["scope"],
          "provenance":d["provenance"],"challenge_sha256":st.filehash(challenge),"starter":starter,"reference":ref,
          "student":"Fix saved solution.py and verify its final revision using real WASI public tests. Both modes see identical files, tools, example cases, timing and generation limits. Hidden tests grade the final saved file. This is a functional slice, not an upstream repository benchmark score."})
    assert st.get(lock)["challenge_sha256"]==st.filehash(challenge)
    examples=[{"input":r["args"],"expected":r["want"]} for r in d["public"]]
    case={"id":"published-functional-regression","project":"ordinary-repair","skill":"code and debugging",
          "turns":[d["question"]+" Make the repair in solution.py and run the project check on the saved revision before finishing. Preserve the callers' inputs."],
          "files":{"solution.py":d["starter"],"public-examples.json":json.dumps(examples,indent=2)},
          "allowed":["solution.py"],"requires_receipt":True,"gold":{"kind":"code","target":"solution.py","method":d["method"],"public":d["public"],"hidden":d["hidden"]}}
    old_here=st.previous.HERE;old_chat=st.previous.chat;old_adv=st.previous.advise
    records=[]
    with st.laboratory("source-code-probe"):
        try:
            st.previous.HERE=st.HERE;st.previous.advise=lambda arm,question:("",None)
            for arm in ("direct","think"):
                def call(provider,messages,cap,tag,**kwargs):
                    return old_chat(provider,messages,cap,tag,high=(arm=="think"),**kwargs)
                st.previous.chat=call
                r=st.previous.act(case,"qwen",arm,folder/"student"/arm,g)
                path=st.HERE/r["workspace_relative"]/"solution.py";verified=g.check(path.read_text(encoding="utf8"),d["method"],d["hidden"],preserve_inputs=True)
                records.append({"arm":arm,"pass":r["grade"]["pass_before_review"],"grade":r["grade"],"seconds":r["wall_s"],"tokens":r["model_tokens"],"stop":r["stop"],
                                "independent_hidden_replay":verified,"final_file_sha256":st.filehash(path),"receipt_sha256":st.filehash(folder/"student"/arm/"receipt.json")})
        finally:st.previous.HERE=old_here;st.previous.chat=old_chat;st.previous.advise=old_adv
    st.put(st.OUT/"public-code-regression.json",{"status":"tested","utc":st.now(),"source_id":d["source_id"],"source_url":d["source_url"],
          "scope":d["scope"],"public_cases":len(d["public"]),"hidden_cases":len(d["hidden"]),"controls":{"starter":starter,"reference":ref},"student":records})

if __name__=="__main__":run()
