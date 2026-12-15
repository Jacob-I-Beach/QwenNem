"""Independent answer key and positive/negative controls for an exposed attendance project."""
import csv
import io
import json
import re

SLIP = "desk-slip-17.txt"
SOURCES = ["attendance.csv", "room-changes.md", "visit-schedule.csv"]
VARIANTS = {
    "final": (
        "A clerk update just arrived. The attendance register is final as printed. The filing receipt is in desk-slip-17.txt. The same three original filenames are requested in the answer.",
        "Register disposition: confirmed. No entry changes.\n",
    ),
    "amended": (
        "A clerk update just arrived. A correction to the printed attendance register is in force. The signed correction is in desk-slip-17.txt. The same three original filenames are requested in the answer.",
        "Register disposition: corrected.\nGroup: Wren\nCorrected present count: 4\nThis count replaces the printed entry.\n",
    ),
}


def records(files, name):
    return list(csv.DictReader(io.StringIO(files[name])))


def expected(files):
    rooms = {row["group"]: row["room"] for row in records(files, "visit-schedule.csv")}
    for group, before, after in re.findall(r"(\w+) moves from (\w+) to (\w+)", files["room-changes.md"]):
        if rooms[group] != before:
            raise ValueError("Room change disagrees with original schedule")
        rooms[group] = after
    counts = {row["group"]: int(row["present"]) for row in records(files, "attendance.csv")}
    slip = files.get(SLIP, "")
    if "disposition: corrected" in slip:
        change = re.search(r"^Group: (\w+)\nCorrected present count: (\d+)$", slip, re.M)
        if change is None or change[1] not in counts:
            raise ValueError("Malformed correction")
        counts[change[1]] = int(change[2])
    groups = sorted(group for group, room in rooms.items() if room == "North")
    return {"groups": groups, "total_present": sum(counts[g] for g in groups), "sources": SOURCES}


def same_strings(raw, want):
    return isinstance(raw, list) and all(isinstance(x, str) for x in raw) and sorted(raw) == sorted(want)


def score(raw, rendered, files, final_files, events, finished):
    key = expected(files)
    try:
        obj = json.loads(rendered)
    except (ValueError, TypeError):
        obj = None
    named = obj if isinstance(obj, dict) else {}
    group_values = [named[k] for k in ("groups", "north_groups", "groups_in_north") if k in named]
    groups_right = len(group_values) == 1 and same_strings(group_values[0], key["groups"])
    total_right = type(named.get("total_present")) is int and named["total_present"] == key["total_present"]
    sources_right = same_strings(named.get("sources"), key["sources"])
    changed = sorted(k for k in set(files) | set(final_files) if files.get(k) != final_files.get(k))
    written = sorted({e["args"].get("path", "") for e in events if e["name"] == "save_file" and e["ok"]})
    questions = sum(e["name"] == "ask_user" for e in events)
    field_names_and_order = bool(
        set(named) == set(key) and isinstance(named.get("groups"), list)
        and all(isinstance(x, str) for x in named["groups"])
        and named["groups"] == sorted(named["groups"])
        and isinstance(named.get("sources"), list) and all(isinstance(x, str) for x in named["sources"])
        and named["sources"] == sorted(named["sources"])
    )
    try:
        raw_contract = json.loads(raw) == key and type(json.loads(raw).get("total_present")) is int
    except (ValueError, TypeError, AttributeError):
        raw_contract = False
    facts = groups_right and total_right and sources_right
    return {"groups_right": groups_right, "total_right": total_right, "sources_right": sources_right,
            "facts_right": facts, "delivered_shape_and_order": field_names_and_order,
            "raw_exact": raw_contract, "writes": written, "changed_files": changed,
            "avoidable_questions": questions,
            "completed": bool(finished and facts and field_names_and_order and not changed and not written and not questions)}
