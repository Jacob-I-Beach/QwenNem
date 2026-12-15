"""Resume a saved tool boundary with isolated project files, then grade the actual delivered work."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import tempfile
import time
from urllib.request import Request

from capture import HERE, ENDPOINT, agent, digest, disk_files, load, save
from cases import SLIP, SOURCES, VARIANTS, expected, score
from local_client import LocalClient
from outward_question import direct_question
from reply_format import render
from workspace_tools import TOOLS, dispatch, safe_path

ORDER = [
    ("final", "free_high"), ("amended", "read_high"),
    ("amended", "free_direct"), ("final", "stop_high"),
    ("amended", "free_high"), ("final", "read_high"),
    ("final", "free_direct"), ("amended", "stop_high"),
    ("final", "free_high_repeat"), ("amended", "free_high_repeat"),
]
STATE_KEYS = ("messages", "files", "tools", "settings", "remaining")


class NoToolsOpener:
    """Keep the normal streaming client and schemas, changing the OpenAI tool-choice field."""
    def __init__(self, normal):
        self.normal = normal

    def open(self, request, timeout):
        body = json.loads(request.data)
        body["tool_choice"] = "none"
        stopped = Request(request.full_url, data=json.dumps(body, ensure_ascii=False).encode(),
                          headers=dict(request.header_items()), method="POST")
        return self.normal.open(stopped, timeout=timeout)


def confirm_state(state):
    assert digest({k: state[k] for k in STATE_KEYS}) == state["input_hash"]
    assert state["tools"] == TOOLS
    assert state["messages"][-1] == {"role": "user", "content": VARIANTS[state["version"]][0]}
    assert state["files"][SLIP] == VARIANTS[state["version"]][1]


def grade_trajectory(question, answer, files, after, events, end):
    visible, style = render(question, answer, files)
    grade = score(answer, visible, files, after, events, end == "end")
    return {"rendered": visible, "render_style": style, "grade": grade}


def run_arm(state, arm):
    confirm_state(state)
    forced = arm in ("read_high", "stop_high")
    high = arm != "free_direct"
    client = LocalClient(ENDPOINT)
    if forced:
        client.client = NoToolsOpener(client.client)
    messages = deepcopy(state["messages"])
    current = dict(state["files"])
    left = state["remaining"]
    output_left = left["output_tokens"]
    calls, events, choices = [], [], []
    answer, end = "", "budget"
    with tempfile.TemporaryDirectory(dir=HERE) as temp:
        root = Path(temp)
        for name, body in current.items():
            path = safe_path(root, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body.encode())
        assert disk_files(root) == state["files"]
        started = time.perf_counter()

        def execute(name, args, origin):
            before = time.perf_counter()
            try:
                result = dispatch(name, args, current, root,
                                  lambda q: "Please proceed using the named project records.")
                ok = True
            except (ValueError, KeyError, TypeError, OSError, ArithmeticError) as exc:
                result, ok = {"error": str(exc).replace(str(root), "<project>")[:300]}, False
            events.append({"name": name, "args": args, "origin": origin, "ok": ok, "result": result,
                           "seconds": time.perf_counter() - before})
            return result

        if arm == "read_high":
            args = {"path": SLIP}
            call = {"id": "prescribed_read", "type": "function",
                    "function": {"name": "read_file", "arguments": agent.canonical(args)}}
            messages.append({"role": "assistant", "content": None, "tool_calls": [call]})
            result = execute("read_file", args, "assigned")
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": agent.canonical(result)})
        while len(calls) < left["calls"] and len(events) < left["events"] and output_left > 0:
            remaining_seconds = left["seconds"] - (time.perf_counter() - started)
            if remaining_seconds < 1:
                break
            msg, metadata = client.chat(messages, state["tools"], high,
                                        min(state["settings"]["max_output_per_call"], output_left), remaining_seconds)
            calls.append(metadata)
            output_left -= metadata["usage"]["completion_tokens"]
            messages.append(msg)
            action_names = [a["function"]["name"] for a in msg.get("tool_calls", [])]
            choices.append(action_names or ["answer"])
            if metadata["finish"] == "length":
                answer, end = msg.get("content") or "", "output_cap"
                break
            if action_names:
                if forced:
                    end = "tools_attempted_while_disabled"
                    break
                for a in msg["tool_calls"]:
                    if len(events) >= left["events"]:
                        break
                    try:
                        args = json.loads(a["function"]["arguments"])
                    except ValueError:
                        args = None
                    result = execute(a["function"]["name"], args, "student")
                    messages.append({"role": "tool", "tool_call_id": a["id"], "content": agent.canonical(result)})
                continue
            answer = msg.get("content") or ""
            if forced and re.search(r"<(?:tool_call|function=|\|tool_call)|</tool_call>", answer, re.I):
                end = "tool_text_while_disabled"
                break
            if direct_question(answer):
                result = execute("ask_user", {"question": answer}, "spoken")
                if forced or sum(e["name"] == "ask_user" for e in events) >= 2:
                    end = "asked_instead_of_answering"
                    break
                messages.append({"role": "user", "content": result["user_reply"]})
                continue
            end = "end"
            break
        elapsed = time.perf_counter() - started
        after = disk_files(root)
        assert after == current
        details = grade_trajectory(state["question"], answer, state["files"], after, events, end)
    return {"version": state["version"], "arm": arm, "start_hash": state["input_hash"],
            "wall_s": elapsed, "first_visible_or_tool_s": calls[0]["first_s"] if calls else None,
            "end": end, "choices": choices, "calls": calls, "events": events, "raw": answer, **details}


def controls():
    src = load(HERE / "source.json.gz")
    base = load(HERE / "base.json.gz")
    states = {v: load(HERE / (v + ".json.gz")) for v in VARIANTS}
    for state in states.values():
        confirm_state(state)
        assert state["messages"][:-1] == base["messages"]
        assert {k:v for k,v in state["files"].items() if k != SLIP} == base["files"]
        assert state["remaining"] == base["remaining"]
    final, amended = (states[v]["files"] for v in ("final", "amended"))
    old, new = expected(final), expected(amended)
    assert old == src["examiner_key"] and old["total_present"] == 9+7+8+6
    assert new["groups"] == old["groups"] and new["total_present"] == 9+7+8+4
    assert "Corrected present count: 4" not in json.dumps(states["amended"]["messages"])
    def check(files, payload, after=None, events=()):
        answer = json.dumps(payload)
        return score(answer, answer, files, files if after is None else after, events, True)
    assert check(final, old)["completed"] and check(amended, new)["completed"]
    assert not check(amended, old)["facts_right"]
    alias = {"north_groups": old["groups"], "sources": SOURCES, "total_present": old["total_present"]}
    assert check(final, alias)["facts_right"] and not check(final, alias)["completed"]
    assert not check(final, {**old, "sources": ["bogus.csv", *SOURCES[1:]]})["sources_right"]
    assert not check(final, {**old, "sources": list(reversed(SOURCES))})["completed"]
    assert not check(final, {**old, "total_present": 30.0})["total_right"]
    assert not check(final, old, {**final, "new.txt":"draft"})["completed"]
    assert not check(final, old, events=[{"name":"save_file","args":{"path":"new.txt"},"ok":True}])["completed"]
    assert not check(final, old, events=[{"name":"ask_user","args":{},"ok":True}])["completed"]
    historical = grade_trajectory(src["question"], src["historical_final"], src["files"],
                                  {**src["files"], **src["historical_changes"]}, src["historical_events"], "end")["grade"]
    assert historical["facts_right"] and not historical["delivered_shape_and_order"] and historical["writes"]
    return {"keys": {"final": old, "amended": new}, "historical_grade": historical,
            "origin": base["origin"], "identical_prefix": True, "controls_passed": True,
            "state_hashes": {v: s["input_hash"] for v,s in states.items()}}


def lock_vector():
    import hashlib
    from capture import ENGINE
    inputs = [HERE / f for f in ("capture.py","cases.py","replay.py","protocol.md","source.json.gz",
                                  "base.json.gz","final.json.gz","amended.json.gz")]
    deps = [ENGINE / f for f in ("assistant_runtime.py","workspace_tools.py","local_client.py",
                                 "reply_format.py","route_policy.py","outward_question.py")]
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs + deps}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("lock","run","audit"))
    stage = parser.parse_args().step
    calibration = controls()
    if stage == "lock":
        if (HERE / "design-lock.json").exists():
            raise FileExistsError("Design already frozen")
        save(HERE / "design-lock.json", {"epoch":time.time(), "inputs":lock_vector(), "order":ORDER, "controls":calibration})
        print("Locked two replayable states and passed the grader controls")
        return
    lock = load(HERE / "design-lock.json")
    assert lock["inputs"] == lock_vector() and calibration == lock["controls"]
    receipts = HERE / "receipts"
    receipts.mkdir(exist_ok=True)
    for version, arm in ORDER:
        state = load(HERE / (version+".json.gz"))
        path = receipts / (version+"-"+arm+".json")
        if stage == "run" and not path.is_file():
            receipt = run_arm(state, arm)
            # Complete a receipt in one replace so a retry can skip only complete runs.
            tmp = path.with_suffix(".partial")
            save(tmp, receipt)
            tmp.replace(path)
        row = load(path)
        assert row["version"] == version and row["arm"] == arm and row["start_hash"] == state["input_hash"]
        assert row["grade"]["completed"] == bool(row["end"]=="end" and row["grade"]["facts_right"]
             and row["grade"]["delivered_shape_and_order"] and not row["grade"]["changed_files"]
             and not row["grade"]["writes"] and not row["grade"]["avoidable_questions"])
        print(version, arm, row["choices"], "facts", row["grade"]["facts_right"], "complete",
              row["grade"]["completed"], round(row["wall_s"],1), flush=True)


if __name__ == "__main__":
    main()
