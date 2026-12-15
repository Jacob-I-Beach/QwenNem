"""Measure a natural-language callback bug without changing primary study receipts."""
import argparse
from pathlib import Path
import field as f
from outward_question import direct_question
import teaching


CONTROLS=[
    ('The guide asks “Which desk is open?” The archive identifies North Desk.',False),
    ('The question was "Which is larger?" First.',False),
    ('The final value is B.\n> Which is correct?',False),
    ('Use `Which one?` as the literal label.',False),
    ('Which door matters? The west one covers both conditions.',False),
    ('18',False),
    ('I saved the revised pass. The work is complete.',False),
    ('Should I use "North" or "West"?',True),
    ('Both files are labelled “master”. Which identifier should I use?',True),
    ('Please specify the proof identifier.',True),
    ('What would you like me to do with the unused parts?',True),
    ('Could you confirm the final date?',True),
    ('The cabinets share a name. Which one?',True),
    ('Where should I save the requested file?',True)]


def freeze():
    dst=f.OUT/"callback-protocol.json"
    if dst.exists():raise FileExistsError(dst)
    cases=[c["id"] for c in f.jobs("unseen") if c["id"]=="puzzle-dispatch--brief" or c["gold"]["kind"]=="clarify"]
    controls=[{"text":t,"wanted":v,"old":f.natural_question(t),"new":direct_question(t)} for t,v in CONTROLS]
    assert len(cases)==3 and all(x["wanted"]==x["new"] for x in controls)
    f.put(dst,{"utc":f.now(),"trigger":"The legacy text detector simulated a user callback when the model quoted the question Which is larger? and then supplied an answer. This triggered additional interactions. The eight recorded broad callbacks for all lessons include that false positive and subsequent responses.",
               "design":"Diagnostic replay on the affected question plus both required-choice cases from the original held-out set. Compare only the free-text callback detector under the all-lessons condition, interleaving arms on pristine project copies. Explicit ask_user calls always reach the user in both conditions. Fourteen labelled sentence controls check quotations, code, and genuine requests. This is a narrow engineering audit on known cases.",
               "cases":cases,"controls":controls,"files":{n:f.sha((f.HERE/n).read_bytes()) for n in ("question_probe.py","outward_question.py")}})


def run():
    lock=f.read(f.OUT/"callback-protocol.json")
    assert all(f.sha((f.HERE/n).read_bytes())==h for n,h in lock["files"].items())
    cases={c["id"]:c for c in f.jobs("unseen")};old=f.natural_question;adv=f.advise
    results=[];grader=f.Grader()
    with f.local_engine("question-replay"):
        try:
            f.advise=lambda arm,utterance:teaching.advice("all",utterance)
            for i,case in enumerate(lock["cases"]):
                for name in (("legacy","quoted_aware") if i%2==0 else ("quoted_aware","legacy")):
                    f.natural_question=old if name=="legacy" else direct_question
                    results.append(f.act(cases[case],"qwen",name,f.RUNS/"callback-replay"/name/case,grader))
        finally:f.natural_question=old;f.advise=adv
    f.put(f.OUT/"callback-results.json",{"runs":results,"utc":f.now()})


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",choices=("freeze","run"))
    if p.parse_args().stage=="freeze":freeze()
    else:run()
