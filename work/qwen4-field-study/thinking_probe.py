"""Matched thinking/direct trials following the first broad, direct-generation results."""
import argparse
from pathlib import Path
import field as f


ARMS = ("thinking_direct", "thinking_high")
KINDS = {"code", "brief", "exact"}


def selected():
    return sorted((c for c in f.jobs("unseen") if c["gold"]["kind"] in KINDS),
                  key=lambda c: f.sha("thinking-pairs-115|" + c["id"]))


def freeze():
    dest = f.OUT / "thinking-protocol.json"
    if dest.exists():
        raise FileExistsError(dest)
    f.put(dest, {
        "utc": f.now(),
        "source_sha256": f.sha(Path(__file__).read_bytes()),
        "status": "Follow-up motivated by low direct constraint-task completion after seeing the broad results. These are fresh executions on previously evaluated projects, so they are diagnostic replication.",
        "hypothesis": "Allowing extra internal computation will help more with constraints than an equivalent setting helps on elementary short answers. Coding can lose output room under the common deployment budget.",
        "cases": [c["id"] for c in selected()],
        "design": "Paired counterbalanced fresh copies of every held-out code, constraint-reasoning and concise-answer job. Same adaptive engine, model, tool set, direct neutral system, unset lesson guidance and 300-second job budget. Alternate the ordering within each case. Low turns thinking off. High permits internal computation counted within the same 1152 tokens per request and 4000 per job, with at least 400 tokens reserved by the template when the budget allows. Score final disk state and answers by the original rubric. Report all caps and timing. The short-answer content sensitivity uses the existing blind transcription rule.",
        "decision": "Keep a mode as a candidate for a task family if more of its actual tasks finish. Report its time and completions per minute. This small exploratory comparison does not set a global default."
    })


def run():
    p = f.read(f.OUT / "thinking-protocol.json")
    assert p["source_sha256"] == f.sha(Path(__file__).read_bytes())
    cases = selected()
    assert p["cases"] == [c["id"] for c in cases]
    original = f.chat
    original_advice = f.advise
    records = []
    g = f.Grader()
    with f.local_engine("thinking-pairs"):
        try:
            f.advise = lambda arm, text: ("", None)
            for i, case in enumerate(cases):
                for arm in (ARMS if i % 2 == 0 else reversed(ARMS)):
                    def call(provider, messages, cap, tag, **kwargs):
                        return original(provider, messages, cap, tag, high=arm == "thinking_high", **kwargs)
                    f.chat = call
                    root = f.RUNS / "thinking-pairs" / arm / case["id"]
                    records.append(f.act(case, "qwen", arm, root, g))
        finally:
            f.chat = original
            f.advise = original_advice
        f.put(f.OUT / "thinking-results.json", {"runs":records, "utc":f.now()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("freeze","run"))
    if parser.parse_args().stage == "freeze":
        freeze()
    else:
        run()
