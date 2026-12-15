"""Capture the messages at a real local tool boundary. Only synthetic project data enter a snapshot."""
import argparse
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ENGINE = HERE / "engine"
if not ENGINE.is_dir():
    ENGINE = HERE.parents[1] / "outputs" / "Qwen4-route-transfer" / "local-assistant"
sys.path.insert(0, str(ENGINE))
import assistant_runtime as agent
from local_client import LocalClient
from workspace_tools import TOOLS, dispatch
from cases import SLIP, VARIANTS, expected

ENDPOINT = "http://127.0.0.1:8097"
SETTINGS = {"model": "qwen4-local", "temperature": 0, "seed": 731204, "initial_route": "focus",
            "max_job_seconds": 230, "max_job_calls": 9, "max_job_output_tokens": 3200, "max_job_events": 12,
            "max_output_per_call": 1000, "high_thinking_tokens_at_full_per_call_budget": 700}


def digest(value):
    return hashlib.sha256(agent.canonical(value).encode()).hexdigest()


def save(path, value):
    data = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    if path.suffix == ".gz":
        data = gzip.compress(data, mtime=0)
    path.write_bytes(data)


def load(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def disk_files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes().decode() for p in sorted(root.rglob("*")) if p.is_file()}


def prepare_source():
    previous = HERE.parent / "qwen4-route-transfer"
    out = HERE.parents[1] / "outputs" / "Qwen4-route-transfer"
    archive = previous / "long" / "map-club-kits.json.gz"
    files = load(archive)
    packet = load(previous / "examiners" / "b.json")
    project = next(p for p in packet["projects"] if p["name"] == "map-club-kits")
    case = next(row for row in project["cases"] if row["id"] == "map-room-headcount")
    history = next(r for r in load(out / "long-results.json")["trials"]
                   if r["job"].endswith("--map-room-headcount") and r["arm"] == "focus")
    assert expected(files) == case["answer"]
    assert agent.digest(agent.assemble(case["question"], files, "focus")[0]) == history["packet_sha256"]
    save(HERE / "source.json.gz", {"files": files, "question": case["question"], "examiner_key": case["answer"],
         "historical_initial_hash": history["packet_sha256"], "historical_final": history["final"],
         "historical_events": history["events"], "historical_changes": history["changed"]})


class BoundaryReached(Exception):
    pass


class CaptureClient:
    def __init__(self, live, root):
        self.live = live
        self.root = root
        self.calls = []
        self.snapshot = None

    def chat(self, messages, tools, high, limit, remaining):
        if messages[-1]["role"] == "tool":
            actions = {a["id"]: a["function"]["name"] for m in messages
                       if m["role"] == "assistant" for a in m.get("tool_calls", [])}
            last_assistant = max(i for i, m in enumerate(messages) if m["role"] == "assistant")
            batch = messages[last_assistant + 1:]
            reached = any(actions[m["tool_call_id"]] == "calculate" and
                          json.loads(m["content"]).get("value") == 30 for m in batch if m["role"] == "tool")
            previous_writes = "save_file" in actions.values()
            if reached and not previous_writes:
                spent = sum(c["usage"]["completion_tokens"] for c in self.calls)
                self.snapshot = {"messages": deepcopy(messages), "tools": deepcopy(tools),
                    "files": disk_files(self.root), "settings": SETTINGS, "capture_calls": self.calls,
                    "remaining": {"seconds": remaining, "calls": 9-len(self.calls), "output_tokens": 3200-spent,
                                  "events": 12-sum(m["role"] == "tool" for m in messages)}}
                raise BoundaryReached()
        response, meta = self.live.chat(messages, tools, high, limit, remaining)
        self.calls.append(meta)
        return response, meta


def capture():
    source = load(HERE / "source.json.gz")
    live = LocalClient(ENDPOINT)
    with tempfile.TemporaryDirectory(dir=HERE) as temp:
        root = Path(temp) / "project"
        watch = CaptureClient(live, root)
        try:
            finished = agent.run(watch, source["question"], source["files"], "focus", root,
                                 lambda q: "Please use the project records.", max_seconds=230)
        except BoundaryReached:
            state = watch.snapshot
            origin = "fresh student-selected calculator call"
        else:
            # The earlier receipt contains the action and result but omits the original call ID and assistant message.
            e = source["historical_events"][0]
            if e["name"] != "calculate":
                raise ValueError("Missing historical calculator action")
            result = dispatch("calculate", e["args"], source["files"], root, lambda q: "")
            assert result == e["output"] == {"value": 30}
            packet, _ = agent.assemble(source["question"], source["files"], "focus")
            call = {"id": "reconstructed_calc", "type": "function",
                    "function": {"name": "calculate", "arguments": agent.canonical(e["args"])}}
            messages = [{"role":"system","content":agent.SYSTEM},{"role":"user","content":packet},
                        {"role":"assistant","content":None,"tool_calls":[call]},
                        {"role":"tool","tool_call_id":call["id"],"content":agent.canonical(result)}]
            state = {"messages": messages, "tools": TOOLS, "files": source["files"], "settings": SETTINGS,
                     "capture_calls": watch.calls, "remaining": {"seconds": 180, "calls": 8, "output_tokens": 2400, "events": 11},
                     "fresh_attempt_stop": finished["stop"]}
            origin = "controlled reconstruction of historical action; fresh attempt did not reach the boundary"
    assert state["files"] == source["files"]
    state["origin"] = origin
    state["question"] = source["question"]
    state["saved_utc_epoch"] = time.time()
    save(HERE / "base.json.gz", state)
    for version, (notice, slip) in VARIANTS.items():
        versioned = deepcopy(state)
        versioned["messages"].append({"role": "user", "content": notice})
        versioned["files"][SLIP] = slip
        versioned["version"] = version
        versioned["input_hash"] = digest({k: versioned[k] for k in ("messages","files","tools","settings","remaining")})
        save(HERE / (version + ".json.gz"), versioned)
    print(origin, "prefix calls", len(state["capture_calls"]), flush=True)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("step", choices=["prepare","capture"])
    arg = cmd.parse_args()
    prepare_source() if arg.step == "prepare" else capture()
