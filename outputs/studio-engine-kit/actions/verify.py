"""Regrade saved synthetic observations offline with an independent 3x3 search."""
import json
from functools import lru_cache
from pathlib import Path
from statistics import median
from collections import Counter

def wins(pos, side):
    lines = [pos[k:k+3] for k in (0,3,6)]
    lines += [pos[k::3] for k in range(3)]
    return side*3 in lines + [pos[::4], pos[2:7:2]]

def choices(pos, side):
    return {str(i+1): pos[:i]+side+pos[i+1:] for i, mark in enumerate(pos) if mark == "."}

@lru_cache(None)
def search(pos, side):
    if wins(pos,"X"): return -1
    if wins(pos,"O"): return 1
    if "." not in pos: return 0
    other = "O" if side == "X" else "X"
    pick = min if side == "X" else max
    return pick(search(child,other) for child in choices(pos,side).values())

def main():
    if not __debug__: raise RuntimeError("Assertions required")
    rows = json.loads(Path(__file__).with_name("positions.json").read_bytes())
    assert len(rows)==len(set(r["position"]for r in rows))==12
    assert Counter(r["kind"] for r in rows)=={"win":4,"block":4,"deeper":4}
    scores=Counter()
    for r in rows:
        pos = r["position"]
        assert len(pos)==9 and not set(pos)-set("XO.")
        assert pos.count("X")==pos.count("O")+1
        assert not wins(pos,"X") and not wins(pos,"O")
        legal = choices(pos,"O")
        assert r["chosen"] in legal and {a["id"] for a in r["actions"]}==set(legal)
        labels = {i:"win now" if wins(child,"O") else "allows loss next turn" if any(
            wins(answer,"X") for answer in choices(child,"X").values()
        ) else "safe" for i,child in legal.items()}
        assert labels == {a["id"]:a["label"] for a in r["actions"]}
        expected = "win" if "win now" in labels.values() else "block" if "allows loss next turn" in labels.values() else "deeper"
        assert r["kind"]==expected
        score={key:search(child,"X") for key,child in legal.items()}
        assert score==r["outcomes"]
        assert [k for k,v in score.items() if v==max(score.values())]==[r["best"]]
        scores[expected] += r["best"]==r["chosen"]
    print("12 legal choices. Best moves",dict(scores))
    assert scores=={"win":4,"block":4,"deeper":2}
    print("Median warm choice in seconds",median(r["seconds"]for r in rows[1:]))

if __name__=="__main__":main()
