"""Asterwick / Teleonomic. Paired interruption diagnostic for local text servers.

No arguments run an offline self-test. Live calls use only invented text on
127.0.0.1. Restart the same local server before each arm. See --help.
Uses only the standard library. Python 3.11+.
"""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import random
import re
import sys
import time

VERSION = 1
FAMILIES = ("festival", "exhibit")
ARMS = ("plain", "interrupted")
FIELDS = ("family", "rows", "seed", "model", "profile", "max_tokens")
CODES = "ALMOND BEECH CEDAR DRIFT EMBER FROST GLASS HAZEL INDIGO JADE KITE LINEN MINT NORTH OPAL PEAR QUARTZ RUST SILK TIDE".split()
RETURNS = ("return", "return_revised")
MAIN = ("opening", "return", "revision", "return_revised")


def digest(data):
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode()).hexdigest()


def project(family, rows, seed, revised):
    """The same amendment changes both requested fields near the start."""
    if family not in FAMILIES or type(rows) is not int or not 60 <= rows <= 3500:
        raise ValueError("Choose a supported family and 60 to 3500 rows")
    if type(seed) is not int or not 0 <= seed < 2**31:
        raise ValueError("Choose a seed in 0..2147483647")
    rng = random.Random(seed)
    key, first, second, new, other, decoy, draft = rng.sample(CODES, 7)
    a, b = (new, other) if revised else (first, second)
    if family == "festival":
        lines = [f"Pass {i:04d} | area {rng.randrange(10, 200)} | gate {rng.randrange(10, 70)} | checked."
                 for i in range(rows)]
        lines[3] = f"Signed routing for band {key}. Stage {a}. Entrance {b}."
        lines[-8] = f"Unsigned draft for band {key}. Stage {decoy}. Entrance {draft}."
        question = f"Which stage was signed for band {key}?"
        follow = f"Which entrance was signed for that same band {key}?"
    else:
        lines = [f"Box {i:04d} contains {rng.randrange(5, 80)} prints from {rng.randrange(1820, 1980)}."
                 for i in range(rows)]
        lines[3] = f"Current display list assigns collection {key} to cabinet {a}, label {b}."
        lines[rows // 2] = f"Withdrawn display list assigns collection {key} to cabinet {decoy}, label {draft}."
        question = f"Give the current cabinet for collection {key}."
        follow = f"Give the current label for that collection {key}."
    initial = [{"role": "system", "content": "Use this record only. Reply with just the one uppercase code requested."},
               {"role": "user", "content": "\n".join(lines + [question])}]
    return initial, follow + " Only its code.", a, b


def schedule(config):
    """Feed the actual opening answer into its own follow-up in each revision."""
    if config["arm"] not in ARMS:
        raise ValueError("Invalid arm")
    for amended, (start, end) in enumerate(zip(MAIN[::2], RETURNS)):
        history, question, first, second = project(config["family"], config["rows"], config["seed"], amended)
        reply = yield start, history, first
        if config["arm"] == "interrupted":
            word = ("VIOLET", "AMBER")[amended]
            aside = "\n".join(f"Ticket {i:03d} was checked." for i in range(90))
            yield "aside" + str(amended + 1), [
                {"role": "user", "content": aside + f"\nReply only with the word {word}."}
            ], word
        yield end, history + [{"role": "assistant", "content": reply},
                              {"role": "user", "content": question}], second


def body(config, messages):
    data = dict(model=config["model"], messages=messages, stream=False,
                temperature=0, max_tokens=config["max_tokens"])
    if config["profile"] in ("strata", "llama"):
        data["reasoning_effort"] = "none" if config["profile"] == "strata" else "off"
        data["chat_template_kwargs"] = {"enable_thinking": False}
    elif config["profile"] != "standard":
        raise ValueError("Unknown profile")
    return data


def local(port):
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("Invalid local port")
    def call(request, step):
        headers = {"Content-Type": "application/json"}
        if os.getenv("LOCAL_BENCH_KEY"):
            headers["Authorization"] = "Bearer " + os.environ["LOCAL_BENCH_KEY"]
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=600)
        try:
            conn.request("POST", "/v1/chat/completions", json.dumps(request).encode(), headers)
            with conn.getresponse() as response:
                if response.status != 200:
                    raise RuntimeError(f"{step} returned HTTP {response.status}")
                data = response.read(4 * 1024 * 1024 + 1)
                if len(data) > 4 * 1024 * 1024:
                    raise ValueError("Oversized local response")
                return json.loads(data)
        finally:
            conn.close()
    return call


def count(value, required=False):
    if value is None and not required:
        return
    if type(value) is not int or value < 0:
        raise ValueError("Invalid or missing count")


def check_config(config):
    if set(config) != {*FIELDS, "arm"} or type(config["model"]) is not str or not config["model"].strip():
        raise ValueError("Missing or unexpected configuration")
    if type(config["max_tokens"]) is not int or not 1 <= config["max_tokens"] <= 4096:
        raise ValueError("Invalid output budget")


def measure(config, call, progress=None):
    check_config(config)
    steps = schedule(config)
    records = []
    reply = None
    while True:
        try:
            name, history, expected = steps.send(reply)
        except StopIteration:
            break
        request = body(config, history)
        request_id = digest(request)
        start = time.monotonic_ns()
        result = call(request, name)
        ms = (time.monotonic_ns() - start + 500_000) // 1_000_000
        choices = result.get("choices")
        if not isinstance(choices, list) or len(choices) != 1:
            raise ValueError("Expected one completion")
        choice = choices[0]
        message = choice["message"]
        reply = message.get("content")
        if reply is None:
            reply = ""
        if not isinstance(reply, str):
            raise ValueError("Expected text content")
        usage = result.get("usage") or {}
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens")
        if cached is None:
            cached = usage.get("cached_tokens")
        if cached is None:
            cached = (result.get("timings") or {}).get("cache_n")
        clean = choice.get("finish_reason") == "stop" and not (
            message.get("tool_calls") or message.get("function_call"))
        # Never save arbitrary generated prose. Only a single short code can be replayed.
        token = reply if re.fullmatch(r"[ \r\n\t]*[A-Za-z]{1,16}[.]?[ \r\n\t]*", reply) and len(reply) <= 64 else None
        record = dict(step=name, request=request_id, wall_ms=ms, expected=expected,
                      served=result.get("model"), code=token, answer_hash=digest(reply), clean=clean,
                      prompt=usage.get("prompt_tokens"), cached=cached, generated=usage.get("completion_tokens"))
        records.append(record)
        if progress:
            progress(record)
    run = dict(version=VERSION, config=config, records=records)
    summarize(run)
    return run


def grade(record):
    code = (record["code"] or "").strip()
    strict = record["clean"] and code == record["expected"]
    relaxed = record["clean"] and code.removesuffix(".").upper() == record["expected"]
    return strict, relaxed


def summarize(run):
    """Rebuild each exact request where a short answer was retained."""
    cfg = run["config"]
    check_config(cfg)
    if run["version"] != VERSION:
        raise ValueError("Unknown record version")
    rows = run["records"]
    steps = schedule(cfg)
    reply, unknown = None, False
    seen = set()
    for row in rows:
        try:
            name, history, expected = steps.send(reply)
        except StopIteration:
            raise ValueError("Extra step") from None
        if (row["step"], row["expected"]) != (name, expected):
            raise ValueError("Step name or expected answer changed")
        if name not in RETURNS or not unknown:
            if row["request"] != digest(body(cfg, history)):
                raise ValueError("Input fingerprint changed")
        if type(row["clean"]) is not bool or not re.fullmatch(r"[0-9a-f]{64}", row["answer_hash"]):
            raise ValueError("Invalid result flags")
        word = row["code"]
        if word is not None and (not isinstance(word, str) or len(word) > 64 or
                                 not re.fullmatch(r"[ \r\n\t]*[A-Za-z]{1,16}[.]?[ \r\n\t]*", word) or
                                 digest(word) != row["answer_hash"]):
            raise ValueError("Response fingerprint changed")
        if name in ("opening", "revision"):
            reply, unknown = word, word is None
        count(row["wall_ms"], True)
        for key in ("prompt", "cached", "generated"):
            count(row[key])
        if row["cached"] is not None and row["prompt"] is not None and row["cached"] > row["prompt"]:
            raise ValueError("Cached count exceeds request")
        seen.add(row["served"])
    if next(steps, None) is not None or not rows or len(seen) != 1:
        raise ValueError("Incomplete run or inconsistent server model")
    strict = sum(grade(r)[0] for r in rows)
    relaxed = sum(grade(r)[1] for r in rows)
    def timed(names):
        return sum(r["wall_ms"] for r in rows if r["step"] in names)
    return dict(exact=strict, normalized=relaxed, requests=len(rows), correct=strict == len(rows),
                opening_ms=timed(["opening"]), revision_ms=timed(["revision"]),
                followup_ms=timed(RETURNS), aside_ms=timed(["aside1", "aside2"]),
                all_ms=sum(r["wall_ms"] for r in rows),
                cached=[r["cached"] for r in rows if r["step"] in RETURNS])


def compare(plain, interrupted):
    a, b = summarize(plain), summarize(interrupted)
    if [r["config"]["arm"] for r in (plain, interrupted)] != list(ARMS):
        raise ValueError("Use plain then interrupted")
    if any(plain["config"][k] != interrupted["config"][k] for k in FIELDS):
        raise ValueError("Different model, profile, problem or budget")
    if not plain["records"][0]["served"] or plain["records"][0]["served"] != interrupted["records"][0]["served"]:
        raise ValueError("Need matching server-reported model names")
    def shared(r):
        return [(v["step"], v["request"]) for v in r["records"] if v["step"] in MAIN]
    if shared(plain) != shared(interrupted):
        raise ValueError("Conversation diverged. The two follow-ups are not matched.")
    return dict(plain=a, interrupted=b,
                extra_followup_ms=b["followup_ms"] - a["followup_ms"] if a["correct"] and b["correct"] else None)


def self_test():
    import copy
    def require(value):
        if not value:
            raise AssertionError("Unexpected diagnostic result")
    def rejects(fn):
        try:
            fn()
        except ValueError:
            return
        raise AssertionError("Invalid comparison passed")
    for family in FAMILIES:
        base = dict(family=family, rows=70, seed=7123, model="self-test", profile="standard", max_tokens=96)
        def sample(arm, changes=None):
            config = dict(base, arm=arm)
            answers = {name: expected for name, _, expected in schedule(config)}
            def call(request, name):
                return dict(model="test", choices=[dict(finish_reason="stop", message=dict(
                    content=(changes or {}).get(name, answers[name])))])
            return measure(config, call)
        a, b = sample("plain"), sample("interrupted")
        for row in b["records"]:
            row["wall_ms"] = 100 if row["step"].startswith("aside") else 10
        for row in a["records"]:
            row["wall_ms"] = 5
        require(compare(a, b)["extra_followup_ms"] == 10)
        require(summarize(b)["cached"] == [None, None])
        old = b["records"][2]["expected"]
        stale = sample("interrupted", {"return_revised": old})
        require(compare(a, stale)["extra_followup_ms"] is None)
        extra = sample("interrupted", {"return": old.lower() + "."})
        require(summarize(extra)["normalized"] == 6 and not summarize(extra)["correct"])
        rejects(lambda: compare(a, sample("interrupted", {"opening": "DIFFERENT"})))
        for key, value in [("request", "mismatch"), ("wall_ms", -1), ("served", "other"),
                           ("expected", "WRONG"), ("answer_hash", "wrong"), ("cached", True)]:
            bad = copy.deepcopy(b)
            bad["records"][0][key] = value
            rejects(lambda: summarize(bad))
        bad = copy.deepcopy(a)
        bad["records"].pop()
        rejects(lambda: summarize(bad))
    print("Offline checks passed for both projects. No server contacted.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--arm", choices=ARMS)
    modes.add_argument("--compare", type=Path, nargs=2, metavar=("PLAIN", "INTERRUPTED"))
    modes.add_argument("--inspect", type=Path)
    cli.add_argument("--port", type=int, help="Local loopback port, optional LOCAL_BENCH_KEY environment variable")
    cli.add_argument("--model", help="Local server model ID. The ID is saved.")
    cli.add_argument("--out", type=Path, help="New local JSON file, never overwritten")
    cli.add_argument("--family", choices=FAMILIES, default="festival")
    cli.add_argument("--seed", type=int, default=75327)
    cli.add_argument("--rows", type=int, default=420)
    cli.add_argument("--max-tokens", type=int, default=128)
    cli.add_argument("--profile", choices=("standard", "strata", "llama"), default="standard",
                     help="Default uses generic chat fields. Optional profiles target the tested Qwen setup.")
    opt = cli.parse_args()
    if not opt.arm and (opt.model or opt.port is not None or opt.out):
        cli.error("Live settings require --arm")
    if opt.compare:
        result = compare(*(json.loads(f.read_bytes()) for f in opt.compare))
        print(json.dumps(result, indent=2))
        extra = result["extra_followup_ms"]
        if extra is None:
            print("Incomplete or incorrect response. No performance conclusion.")
        else:
            print(f"Observed return delay {extra/1000:+.3f} s across two follow-ups, excluding side questions.")
        return
    if opt.inspect:
        print(json.dumps(summarize(json.loads(opt.inspect.read_bytes())), indent=2))
        return
    if not opt.arm:
        self_test()
        return
    if not (opt.port and opt.model and opt.out) or opt.out.exists() or not opt.out.parent.is_dir():
        cli.error("Choose --port, --model and an unused --out in an existing directory")
    run = measure({k: getattr(opt, k) for k in (*FIELDS, "arm")}, local(opt.port))
    with opt.out.open("x", encoding="utf-8") as f:
        json.dump(run, f, indent=2)
    print(json.dumps(summarize(run), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError, RuntimeError, http.client.HTTPException) as exc:
        sys.exit(f"Stopped — {exc}")
