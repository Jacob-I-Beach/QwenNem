"""Check published synthetic C2.1 chat outcomes. No model or UI access."""
import json
from pathlib import Path

cases = json.loads((Path(__file__).with_name("turns.json")).read_text("utf8"))
by_task = {x["task"]: x for x in cases}
if not __debug__:
    raise RuntimeError("Enable assertions")
assert len(by_task) == len(cases) == 9
assert sum(len(c["actions"]) for c in cases) == 14
assert sum(len(c["votes"]) for c in cases) == 12
for c in cases:
    assert c["observed_s"] >= c["native_s"] > 0
    assert c["prompt"] and c["reply"] and len(c["actions"]) == len(c["responses"])
    assert all(0 < v["time_s"] < c["observed_s"] for v in c["votes"])
    if c["task"] not in ("live-deny","resolved-cancel"):
        assert all(x == "observed" for x in c["responses"])
for name in ("project", "live-read"):
    r=by_task[name]
    assert r["actions"] == ["inspect"] and r["reply"] == "MOSS-47"
calc = by_task["live-calc"]
assert calc["actions"] == ["calculate"] and str(63*29) in calc["reply"]
click = by_task["live-button"]
assert click["actions"] == ["inspect", "click"] and "1 approved item" in click["reply"]
change = by_task["live-write"]
assert change["actions"] == ["inspect","type","inspect"] and "Birch Harbor" in change["reply"]
refused = by_task["live-deny"]
assert refused["votes"][0]["decision"] == "Decline" and refused["responses"] == ["blocked"]
vision = by_task["live-look"]
assert vision["actions"] == ["look"] and "orange square" in vision["reply"].lower()
restored = by_task["reopened"]
assert restored["actions"] == ["inspect"] and "0 approved items" in restored["reply"]
stale = by_task["resolved-cancel"]
assert stale["actions"] == ["inspect","type","inspect"]
assert stale["responses"] == ["observed","blocked","blocked"]
assert len(stale["votes"]) == 2 and "no edit" in stale["reply"]
print("C2.1 checked 9 selected synthetic turns, 14 tool requests and 12 decisions.")
print("This checks recorded evidence only. It does not exercise Windows or establish general accuracy.")
