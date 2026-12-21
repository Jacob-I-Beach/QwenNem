"""Compare the exported synthetic tool catalogs and recheck the stopping cases offline."""
import json
from pathlib import Path
from collections import Counter


def check(condition, text):
    if not condition:
        raise ValueError(text)


def main():
    data = json.loads(Path(__file__).with_name("counts.json").read_bytes())
    view = "mcp__generated-ui__generated_ui_show"
    old = data["baseline"]
    a, b = map(set, (old["standalone"], old["workspace"]))
    check(b - a == {view} and not a - b, "The original capability difference changed.")
    rows = data["registered"]
    on, off = rows["standalone"], rows["off_standalone"]
    check(on == rows["workspace"] and off == rows["off_workspace"], "Different session catalogs.")
    check(set(on["direct"]) == b and len(b) == 35, "Direct tool mismatch.")
    check(on["interactive_skill"] and not off["interactive_skill"], "The skill should follow its provider.")
    check(set(off["direct"]) == a, "Opt-out removed more than the view provider.")
    check(len(on["deferred"]) == 29 and set(on["deferred"]) == set(off["deferred"]), "Discovery changed.")
    check(not (set(on["deferred"]) & b), "A direct operation was double-counted.")
    check(data["menus"] == {
        "lookup": [True, True, False],
        "keyword": [True, True, True, False],
        "legit": [True] * 5,
        "exact": [True, True],
    }, "Unexpected search menu history.")
    expected = {"solo": "standalone", "project": "default", "disabled": "standalone"}
    for name, origin in expected.items():
        row = data["model"][name]
        check(row["source"] == origin and row["state"] == "completed", "Incomplete or wrong chat.")
        check(row["tools"] == ([] if name == "disabled" else [view]), "Unexpected execution path.")
        check(row["seconds"] > 0, "Invalid duration.")
    check(data["restart"]["reenabled_tool_calls"] == [view], "Restored tool was not used.")
    check(data["restart"]["after_restart"].startswith(data["restart"]["first"] + " "), "Changed position.")
    print("Matched", len(b), "direct tool schemas and", len(on["deferred"]), "deferred names.")
    print("Recorded calls", dict(Counter(n for row in data["model"].values() for n in row["tools"])))


if __name__ == "__main__":
    main()
