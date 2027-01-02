"""Loss-span and sequence-boundary rehearsal on UTF-8 bytes, without a model tokenizer."""
from dataclasses import dataclass
import json

from cases import digest, wire


ARMS = ("opening", "terminal", "completed", "dense")
WINDOW = 4096


@dataclass(frozen=True)
class Example:
    key: str
    tools: list
    messages: list
    targets: tuple


def require(ok, why):
    if not ok:
        raise ValueError(why)


def examples(records, arm):
    """Only development cases in original client order can enter this rehearsal."""
    require(arm in ARMS, "unknown arm")
    for record in records:
        info, trace = record["provenance"], record["replay"]
        require(info["split"] == "development" and info["layout"] == "client", "excluded record")
        require(record["machine"] and all(record["machine"].values()), "failed replay")
        messages = trace["messages"]
        start = 3 if info["path"] == "recovery" else 1
        require(trace["start"] == start, "prefix boundary")
        targets = tuple(range(start, len(messages), 2))
        require(targets and targets[-1] == len(messages) - 1, "missing answer")
        for i, m in enumerate(messages):
            require(m["role"] == ("user" if i == 0 else "assistant" if i % 2 else "tool"), "role")
            if i % 2:
                if i == len(messages) - 1:
                    require(m["content"] and "tool_calls" not in m, "incomplete answer")
                else:
                    require(m["tool_calls"][0]["id"] == messages[i + 1]["tool_call_id"], "unpaired tool")
        require(digest(trace) == info["replay_sha256"], "unverified replay")
        groups = {"opening": [targets[:1]], "terminal": [targets[-1:]],
                  "completed": [(i,) for i in targets], "dense": [targets]}[arm]
        for group in groups:
            yield Example(info["id"], trace["tools"], messages[:group[-1] + 1], group)


def frames(example):
    yield -1, "tools", example.tools
    for i, message in enumerate(example.messages):
        yield i, message["role"], {k: v for k, v in message.items() if k != "role"}


def pack(examples, limit=WINDOW):
    """One complete example per segment. Offsets are absolute within their block."""
    blocks = []
    for example in examples:
        data = bytearray()
        loss = []
        for i, role, body in frames(example):
            data.extend(b'{"role":' + wire(role) + b',"body":')
            start = len(data)
            data.extend(wire(body))
            if i in example.targets:
                loss.append((start, len(data), "call" if "tool_calls" in body else "final"))
            data.extend(b"}\n")
        require(len(data) <= limit, "whole example exceeds window")
        if not blocks or len(blocks[-1]["data"]) + len(data) > limit:
            blocks.append({"data": bytearray(), "segments": [], "loss": []})
        block = blocks[-1]
        base = len(block["data"])
        block["data"].extend(data)
        block["segments"].append((example.key, base, base + len(data)))
        block["loss"].extend((base + a, base + b, kind) for a, b, kind in loss)
    return blocks


def inspect(examples, blocks, limit=WINDOW):
    """Decode every segment, including frozen key order, and reconstruct its mask."""
    n = 0
    labels = []
    totals = dict(blocks=len(blocks), sequences=len(examples), bytes=0, call=0, final=0)
    for block in blocks:
        raw = bytes(block["data"])
        require(0 < len(raw) <= limit, "block length")
        totals["bytes"] += len(raw)
        offset, expected = 0, []
        for key, left, right in block["segments"]:
            require(n < len(examples) and offset == left < right <= len(raw), "segment boundaries")
            example = examples[n]
            n += 1
            lines = raw[left:right].splitlines(keepends=True)
            require(key == example.key and len(lines) == len(example.messages) + 1, "incomplete segment")
            for line, (i, role, body) in zip(lines, frames(example), strict=True):
                expected_line = wire(dict(role=role, body=body)) + b"\n"
                require(line == expected_line, "changed frame")
                if i in example.targets:
                    require(role == "assistant", "unsupported target")
                    payload = wire(json.loads(line)["body"])
                    end = offset + len(line) - 2
                    kind = "call" if "tool_calls" in body else "final"
                    expected.append((end - len(payload), end, kind))
                    totals[kind] += len(payload)
                    labels.append((key, i, payload))
                offset += len(line)
        require(offset == len(raw) and block["loss"] == expected, "wrong loss spans")
    require(n == len(examples), "lost example")
    return totals, labels


def comparison(records):
    results, labels, inputs = {}, {}, {}
    for arm in ARMS:
        samples = list(examples(records, arm))
        blocks = pack(samples)
        results[arm], labels[arm] = inspect(samples, blocks)
        inputs[arm] = [block["data"] for block in blocks]
    require(labels["completed"] == labels["dense"], "label imbalance")
    require(inputs["terminal"] == inputs["dense"], "input imbalance")
    require(len(labels["terminal"]) == len(labels["opening"]) == len(records), "unmatched cases")
    return results
