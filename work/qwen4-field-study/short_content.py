"""Origin-blind supplementary review of the requested final value on short tasks."""
from pathlib import Path
import json
import hashlib
import secrets
import sys
import field as f


def lock():
    dest = f.OUT / "short-content-protocol.json"
    if dest.exists():
        raise FileExistsError(dest)
    f.put(dest, {
        "utc": f.now(),
        "source": f.sha(Path(__file__).read_bytes()),
        "status": "Supplementary after aggregate main scores and code-family counts. The primary completion rules keep their original force.",
        "rule": "On short-answer and constraint-reasoning tasks, one blinded reader transcribes the last unambiguous answer the response endorses. Ignore decoration and explanation. Do not credit an answer merely mentioned in a calculation, a question, a list of guesses or a rejected alternative. Unresolved conflicting conclusions receive null. The reader sees the question and response without reference keys, provider or method. Compare to the previously validated key only after transcription.",
        "scope": "Separate answer accuracy from format, file scope and the ability to finish. No extra benefit enters the completion metric. The primary panel and this audit use different rubrics and the teacher is one AI reader."
    })


def prepare(stage):
    assert f.read(f.OUT / "short-content-protocol.json")["source"] == f.sha(Path(__file__).read_bytes())
    root = f.HERE / "short" / stage
    if (root / "mapping.json").exists():
        return
    jobs = {c["id"]: c for c in f.jobs("unseen") if c["gold"]["kind"] in ("exact","brief")}
    sources = ("unseen-local.json","unseen-references.json") if stage == "main" else ("native-head-results.json",)
    rows = [r for name in sources for r in f.read(f.OUT / name)["runs"] if r["case"] in jobs]
    salt = secrets.token_bytes(16)
    packets = {}
    mapping = {}
    for r in rows:
        key = hashlib.blake2b((r["case"]+"\0"+r["final"]).encode(), key=salt, digest_size=6).hexdigest()
        packets[key] = {"question":jobs[r["case"]]["turns"][0], "reply":r["final"]}
        mapping.setdefault(key,[]).append({"case":r["case"],"provider":r["provider"],"arm":r["arm"]})
    f.put(root / "packet.json",dict(sorted(packets.items())))
    f.put(root / "mapping.json",mapping)


def finish(stage):
    root = f.HERE / "short" / stage
    mapping = f.read(root / "mapping.json")
    answers = f.read(root / "transcribed.json")
    assert set(answers) == set(mapping)
    jobs = {c["id"]:c for c in f.jobs("unseen")}
    rows = []
    for key, origins in mapping.items():
        value = answers[key]
        assert value is None or isinstance(value,str)
        for r in origins:
            gold = jobs[r["case"]]["gold"]["answers"]
            rows.append({**r, "id":key, "endorsed_answer":value, "correct":value is not None and any(f.normalize(value)==f.normalize(x) for x in gold)})
    f.put(f.OUT / ("short-content-"+stage+".json"), {"items":rows,"utc":f.now()})


if __name__ == "__main__":
    if sys.argv[1]=="lock":
        lock()
    elif sys.argv[1]=="prepare":
        prepare(sys.argv[2])
    else:
        finish(sys.argv[2])
