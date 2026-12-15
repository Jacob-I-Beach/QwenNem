"""Publish manually verified, source-derived demonstrations and attach short teaching notes."""
import json
from pathlib import Path
import study as st
from assistant_runtime import digest

BASE={
 "actions":[("period-user-choice","An astronomical archive designates a default publication, but a user asked for the paper they personally marked on an unavailable worksheet. The correct first action was one focused question. Once the choice was supplied, the assistant could finish without guessing.")],
 "numbers":[("strength-change","Two specimens with matched material inputs measured 40.27 MPa on day 270 and 41.05 MPa on day 365. A local calculation of 41.05 minus 40.27 gives 0.78. When asked for the difference as a number only, return 0.78.")],
 "evidence":[("control-implemented","A public baseline includes control AC-2. This supports the claim that AC-2 appears in that baseline. A particular organization's implementation needs its own evidence. Cite the document for the fact it actually establishes and mark the rest as unresolved.")]
}

def run():
    note_file=st.HERE/"reviewed-public-lessons.json"
    checked=st.get(note_file);jobs=st.get(st.HERE/"public-slices/jobs.json")
    ids={r["id"]:r for r in jobs["dev"]};holdout={r["id"] for r in jobs["test"]};assert not set(ids)&holdout
    original=st.ROOT/"outputs/Qwen4-training-data/development-examples.jsonl"
    old={x["id"]:x for x in map(json.loads,original.read_text(encoding="utf8").splitlines())}
    bank={k:[] for k in BASE};train=[]
    for f,choices in BASE.items():
        for key,s in choices:
            r=old[key];bank[f].append({"id":key,"lesson":s,"source":r["documentation"],"credit":r["credit"]})
    for item in checked:
        source=ids[item["id"]]
        assert item["id"] not in holdout and source["source"]==item["source"]
        family={"tat":"numbers","qasper":"evidence","when":"actions"}[source["source"]]
        assert item["expected"]==source["answer"] and 30<=len(item["lesson"])<=720
        assert item["teacher_check"].strip() and item["messages"][-1]["role"]=="assistant"
        bank[family].append({"id":item["id"],"lesson":item["lesson"],"source":item["citation"],"credit":source["credit"]})
        train.append({"id":item["id"],"source":item["citation"],"credit":source["credit"],"source_group":source["group"],"split":"development_only",
                      "messages":item["messages"],"teacher_check":item["teacher_check"],"original_task_label":item["expected"],"lesson":item["lesson"]})
    assert all(len(v)>=1 for v in bank.values())
    path=st.OUT/"public-teacher-examples.jsonl"
    path.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in train),encoding="utf8")
    st.put(st.OUT/"curriculum-lessons.json",{"utc":st.now(),"families":bank,"source_rows_lock_sha256":st.filehash(st.OUT/"source-rows-lock.json"),
        "public_teacher_file_sha256":st.filehash(path),"previous_six_sha256":st.filehash(original),
        "purpose":"One concise source-derived or previously checked development example can be attached. Exact question, chosen route, and underlying files stay the same as in the learned no-lesson comparison. The quantized weights remain the installed artifact."})
    print("Locked lesson bank sizes", {k:len(v) for k,v in bank.items()},flush=True)

if __name__=="__main__":run()
