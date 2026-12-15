"""Apply one frozen output renderer equally to each strategy. No inference or gold feeds it."""
from collections import Counter,defaultdict
from pathlib import Path
import time
import analyse
import reply_format as fmt
import request_grade
import study as st

def controls():
    files={"notes.md":"One project document"}
    tests=[
      ("Return a JSON object.","Result\n```json\n{\"n\":4,\"sources\":[\"notes.md\"]}\n```\nEvidence follows.",'{"n": 4, "sources": ["notes.md"]}'),
      ("Return a JSON object.","{\"n\":4}\n{\"n\":7}",None),
      ("Return a JSON object.","Example output only:\n{\"n\":4}",None),
      ("Return a JSON object.","{\"n\":5,\"n\":7}",None),
      ("Return a JSON object.","{\"n\":8,\"sources\":[\"missing.md\"]}",None),
      ("Return a JSON object.","{\"n\":73}\nExplanation.",'{"n": 73}'),
      ("Number only.","**17**\n\nCounted the seven boxes and ten extras.","17"),
      ("Give its name only.","**First**\nOther text\n**Second**",None),
      ("Explain the tradeoff.","**Blue**\nDetails follow.",None),
      ("Save a file named output.json.","{\"n\":4}\nA note.",None)]
    for q,raw,want in tests:
        answer,_=fmt.render(q,raw,files)
        assert answer==(raw if want is None else want),(q,answer)
    return len(tests)

def lock():
    dst=st.OUT/"format-design.json"
    if dst.exists():raise FileExistsError(dst)
    assert (st.OUT/"primary-scorecard.json").is_file() and not list((st.HERE/"runs/replication").glob("*/*/receipt.json"))
    st.put(dst,{"utc":st.now(),"controls":controls(),"hashes":{p.name:st.filehash(p) for p in (Path(__file__),st.HERE/"reply_format.py")},
     "trigger":"After viewing the finished primary outputs, we found that several correct objects were followed by explanatory prose. The strict receipt grade is preserved. This directly motivated a backend rendering intervention.",
     "rule":"Use only the request, visible reply, and existing file names. For explicit JSON, emit a unique, block-level, non-conflicting JSON value and preserve its fields as written. When present, a sources list must contain distinct known files. For an explicitly brief reply, consider only an unambiguous marked scalar or standalone number at the boundaries. Leave unsupported, conflicting, or revision answers alone. Never create a file, change a value, sort citations to satisfy a grader, or erase a side effect.",
     "comparison":"Retrospective on 32 primary jobs; prospective on 16 sealed jobs and public-source probes. Apply identically to every strategy, including every fixed control. A formatted failure from wrong content or missing deliverables still fails. Record compute time. Keep strict scores alongside displayed scores. Compare the best formatted control selected on primary with the same formatted control on replication. The CPU selector and task executor cannot see the formatter's grader."})

def score_split(split):
    lock=st.get(st.OUT/"format-design.json")
    assert all(st.filehash(st.HERE/k)==v for k,v in lock["hashes"].items())
    rows,_=analyse.audited_rows(split);jobs={st.key(p,c):(p,c) for _,p,c in st.items()};out=[];changes=[];styles={}
    for r in rows:
        p,c=jobs[r["job"]];start=time.perf_counter()
        answer,mode=fmt.render(c["question"],r["final"],p["files"])
        elapsed=time.perf_counter()-start
        transformed=dict(r,final=answer)
        # Recompute raw content grade using the transformed reply, keeping actual mutations and interactions.
        if not c.get("target"):
            transformed["grade"]={**r["grade"],"answer_ok":request_grade.artifact_matches(answer,c)}
            transformed["grade"]["pass"]=bool(transformed["grade"]["answer_ok"] and r["grade"]["scope_ok"] and r["stop"]=="end")
        g=request_grade.corrected(transformed,c)
        transformed.update(request_grade=g,wall_s=r["wall_s"]+elapsed)
        out.append(transformed);styles.setdefault(r["arm"],Counter())[mode]+=1
        changes.append({"job":r["job"],"arm":r["arm"],"renderer":mode,"strict":r["request_grade"]["pass"],"rendered":g["pass"],"cpu_s":elapsed,
                        "visible_answer_changed":answer!=r["final"],"output":answer[:240] if answer!=r["final"] else None})
    metrics={arm:analyse.summary([r for r in out if r["arm"]==arm]) for arm in sorted(styles)}
    base=analyse.preference(metrics,st.rp.ROUTES) if split=="primary" else st.get(st.OUT/"primary-format.json")["fixed_winner"]
    doc={"utc":st.now(),"split":split,"status":"retrospective" if split=="primary" else "prospective",
         "fixed_winner":base,"metrics":metrics,"style_counts":{k:dict(v) for k,v in styles.items()},"items":changes,
         "paired":{a:analyse.compare(out,a,base) for a in metrics if a!=base},
         "within_learned_lesson":analyse.compare(out,"taught","learned") if split=="replication" else None}
    st.put(st.OUT/(split+"-format.json"),doc)
    print("Rendered",split,[(k,v["completed"]) for k,v in metrics.items()],flush=True)
    return doc

if __name__=="__main__":
    import sys
    stage=sys.argv[1]
    lock() if stage=="lock" else score_split(stage)
