import time
from curriculum import HERE,OUT,put,sha
from transfer import frozen,reserve
if __name__=="__main__":
    frozen();opened=reserve()
    dest=OUT/"grader-lock.json"
    if not dest.exists():
        assert not list((HERE/"runs").glob("*/*.json"))
        put(dest,{"frozen_epoch":time.time(),"candidates_hash":sha(OUT/"candidates-lock.json"),
            "grader_file_sha256":sha(HERE/"grading.py"),"evidence_file_sha256":sha(HERE/"evidence.py"),
            "native_harness_sha256":sha(HERE/"transfer.py"),"known_projects":{x["family"]:x["variants"] for x in opened},
            "adjudication":"Keep the mechanical scores. Review anonymized disagreements and natural-language equivalents against the pre-existing expected outcomes without changing weights, rerunning a scored response, or adding a new task requirement. Report any override with its text and reason.",
            "file_rule":"Exact one-name-per-line output where required, no off-target disk change. Post-write read-back is observable but no extra requirement is added to the sealed specification."})
    print("Grader locked before the first transfer turn.")
