"""Reconcile saved project runs, benchmark sources and frozen controls without inference."""
import gzip
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from environment import LONG_TOOLS, TOOLS
from long_cases import encoders, evidence
from projects import HERE, OUT, ROOT
from run import cost, fsha, put, read, read_log, sha, SMOKE
from gpt5_arm import charge


def tally(rows):
    seconds = sum(r["elapsed_s"] for r in rows)
    finished = sum(r["complete"] for r in rows)
    latencies = [r["first_text_or_tool_s"] for r in rows if r["first_text_or_tool_s"] is not None]
    return {
        "attempted": len(rows), "fully_completed": finished,
        "substantive": sum(r["substantive"] for r in rows), "stops": dict(Counter(r["stop"] for r in rows)),
        "elapsed_s": round(seconds, 3), "median_elapsed_s": statistics.median(r["elapsed_s"] for r in rows),
        "completed_per_minute": round(finished * 60 / seconds, 4),
        "median_first_visible_text_or_tool_s_where_observed": statistics.median(latencies) if latencies else None,
        "attempts_with_visible_text_or_tool_latency": len(latencies),
        "necessary_operator_questions": sum(r["necessary_questions"] for r in rows),
        "other_operator_questions": sum(r["other_questions"] for r in rows),
        "out_of_scope_projects": [r["id"] for r in rows if not r["scope"]],
        "fully_completed_ids": [r["id"] for r in rows if r["complete"]],
    }


def contrast(a, b, order):
    counts = {"both": [], "first_only": [], "second_only": [], "neither": []}
    for ident in order:
        first = a[ident]["complete"]
        second = b[ident]["complete"]
        counts[{(True, True): "both", (True, False): "first_only",
                (False, True): "second_only", (False, False): "neither"}[first, second]].append(ident)
    return counts


def input_separation(protocol, cases):
    result = {}
    for index in (1, 2):
        name = f"commission-archive-{index}"
        body = gzip.decompress((HERE / "sealed" / cases[name]["archive_file"]).read_bytes()).decode()
        records = evidence(index)
        assert body.startswith(records["a"])
        end_early = len(records["a"])
        start_late = body.index(records["c"])
        result[name] = {label: len(enc.encode_ordinary(body[end_early:start_late]))
                        for label, enc in zip(("qwen", "openai_o200k_base"), encoders())}
        assert min(result[name].values()) > 131072
        assert sha(body) == protocol["archives"][name]["archive_sha256"]
    return result


def build():
    protocol = read(OUT / "protocol.json")
    cases = {r["id"]: r for r in read(HERE / "sealed/cases.json")}
    assert fsha(HERE / "sealed/cases.json") == protocol["casefile_sha256"]
    assert all(fsha(HERE / name) == digest for name, digest in protocol["code_sha256"].items())
    assert fsha(OUT / "protocol.json") == read(OUT / "target-addendum.json")["original_protocol_sha256"]
    assert fsha(HERE / "gpt5_arm.py") == read(OUT / "target-addendum.json")["transport_sha256"]
    assert fsha(HERE / "practical.py") == read(OUT / "headroom-extension.json")["code_sha256"]
    checkpoint = read(ROOT / "outputs/Qwen4-supervision/paused-checkpoint.json")
    assert all(fsha(ROOT / name) == digest for name, digest in checkpoint["sha256"].items())
    assert fsha(ROOT / "outputs/Qwen4-supervision/future-replication.zip") == protocol["future_supervision_reserve_sha256"]
    audit = read(HERE / "blind/adjudication.json")
    keys = read(HERE / "blind/key.json")
    scores = read(HERE / "blind/mechanical.json")
    assert set(audit["checked_tickets"]) == set(keys) == set(scores)
    assert not audit["locked_score_overrides"]
    by_run = defaultdict(lambda: defaultdict(dict))
    receipts = []
    matched = defaultdict(lambda: defaultdict(dict))
    encounters = []
    for key, tag in keys.items():
        score = scores[key]
        raw = read(HERE / tag["source"])
        mode, arm, name = tag["condition"], tag["arm"], tag["id"]
        apis = raw.get("api", [])
        if mode != "native":
            assert apis and all(a.get("model") == raw["model"] for a in apis)
            if arm.startswith("gpt"):
                assert all(a.get("http_request_id") for a in apis)
        record = dict(score, ticket=key, model=raw["model"], copied_from=raw.get("reused_from"))
        by_run[mode][arm][name] = record
        first = apis[0] if apis else {}
        if mode in ("primary", "evidence"):
            matched[mode][name][arm] = (first["common_payload_sha256"], raw["initial_file_hashes"])
        paths = score["changes"]
        receipts.append({
            "ticket": key, "study": mode, "arm": arm, "id": name, "model": raw["model"],
            "grade": score, "initial_file_hashes": raw["initial_file_hashes"],
            "final_files_changed": {p: raw["final_files"].get(p) for p in paths},
            "terminal_edits": (raw["terminal"] or {}).get("edits"),
            "terminal_source_ids": (raw["terminal"] or {}).get("source_ids"),
            "last_reply": raw["phase_replies"][-1] if raw["phase_replies"] else None,
            "operator_events": raw["user_interventions"],
            "tools_in_order": [{"name": e["name"], "ok": e.get("ok"), "mutation": bool(e.get("mutation")),
                                "phase": e["phase"]} for e in raw["events"]],
            "provider_requests": [{k: a.get(k) for k in ("model", "http_request_id", "finish", "usage",
                                   "seconds", "common_payload_sha256")} for a in apis],
            "local_load_at_entry": raw.get("admission"), "copied_from": raw.get("reused_from"),
        })
        if cases[name]["kind"] == "long":
            encounters.append({"arm": arm, "mode": mode, "id": name, "full_delivery": score["complete"],
                               "stop": raw["stop"], "seconds": raw["elapsed_s"],
                               "first_text_or_tool_s": raw["first_text_or_tool_s"],
                               "input_tokens": first["usage"].get("prompt_tokens"),
                               "cached_input_tokens": (first["usage"].get("prompt_tokens_details") or {}).get("cached_tokens"),
                               "local_prompt_ms": first.get("timings", {}).get("prompt_ms"),
                               "local_prompt_tps": first.get("timings", {}).get("prompt_per_second"),
                               "local_generation_tps": first.get("timings", {}).get("predicted_per_second"),
                               "edits": (raw["terminal"] or {}).get("edits"),
                               "source_ids": (raw["terminal"] or {}).get("source_ids")})
    primary, diagnostics = protocol["order"], protocol["diagnostic_cases"]
    for mode, names in (("primary", primary), ("evidence", diagnostics)):
        assert set(matched[mode]) == set(names)
        for compared in matched[mode].values():
            assert set(compared) == {"qwen", "gpt41", "gpt5"}
            baseline = compared["qwen"]
            assert all(v == baseline for v in compared.values())
    totals = {mode: {arm: tally(list(rows.values())) for arm, rows in arms.items()}
              for mode, arms in by_run.items()}
    pairs = {f"qwen_vs_{arm}": contrast(by_run["primary"]["qwen"], by_run["primary"][arm], primary)
             for arm in ("gpt41", "gpt5")}
    affected = {arm: contrast(by_run["primary"][arm], by_run["evidence"][arm], diagnostics)
                for arm in ("qwen", "gpt41", "gpt5")}
    headroom = {arm: contrast(by_run["primary"][arm], rows, [i for i in primary if i in rows])
                for arm, rows in by_run["full_headroom"].items()}
    families = {}
    for name in sorted({c["family"] for c in cases.values()}):
        families[name] = {arm: sum(r["complete"] for r in rows.values() if cases[r["id"]]["family"] == name)
                          for arm, rows in by_run["primary"].items()}
    metering = {}
    for arm, file, smoke_cost in (("gpt41", "hosted-usage.jsonl", cost(SMOKE)),
                                  ("gpt5", "gpt5-usage.jsonl", charge(read(HERE / "gpt5-access.json")["usage"]))):
        usage = read_log(HERE / file)
        assert all(isinstance(v["actual_cost"], (int, float)) for v in usage)
        metering[arm] = {"metered_requests_plus_smoke": len(usage) + 1,
                         "estimated_usd_at_published_prices": round(sum(v["actual_cost"] for v in usage) + smoke_cost, 9)}
    metering["total_usd"] = round(sum(v["estimated_usd_at_published_prices"] for v in metering.values()), 9)
    metering["optional_extension_limit"] = "HTTP 429 credit_balance_exhausted" if any(
        "credit_balance_exhausted" in row["error"] for row in read_log(HERE / "transport-errors.jsonl")) else None
    budget_censor = {}
    for arm in ("qwen", "gpt41", "gpt5"):
        capped = [r for r in receipts if r["study"] == "primary" and r["arm"] == arm and r["grade"]["stop"] == "length"]
        budget_censor[arm] = {"length_stopped": len(capped),
                              "final_call_output_tokens": [r["provider_requests"][-1]["usage"].get("completion_tokens") for r in capped],
                              "final_call_provider_reasoning_tokens_where_reported": [
                                  r["provider_requests"][-1]["usage"]["completion_tokens_details"]["reasoning_tokens"]
                                  for r in capped if "reasoning_tokens" in r["provider_requests"][-1]["usage"].get("completion_tokens_details", {})]}
    rows = sorted((r for arms in by_run.values() for rs in arms.values() for r in rs.values()),
                  key=lambda r: (r["condition"], r["arm"], primary.index(r["id"])))
    audit["sensitivity_only"]["model_and_condition"] = [keys[k] for k in audit["sensitivity_only"]["less_strict_listed_slot_reading_additional_tickets"]]
    run_order = {m: {n: v["qwen"][0] for n, v in by_name.items()} for m, by_name in matched.items()}
    full = {"models": {"qwen": "SC117 Qwen4-35B-A3B abliterated, UD-IQ4_XS on the RTX 4060; served as qwen4-local",
                       "gpt41": "gpt-4.1-2025-04-14", "gpt5": "gpt-5-2025-08-07 High"},
            "counts": totals, "paired_primary": pairs, "primary_then_evidence": affected,
            "primary_then_higher_output_cap": headroom, "family_completions_out_of_two": families,
            "length_censoring": budget_censor, "long_context_encounters": encounters,
            "tokens_between_end_of_intake_and_start_of_controlling_bulletin": input_separation(protocol, cases),
            "cost": metering, "case_rows": rows, "verified_matching_first_request_sha256": run_order,
            "protocol_sha256": fsha(OUT / "protocol.json"), "matches_initial_files_and_user_tool_payload": True,
            "tools": {"short": [t["function"]["name"] for t in TOOLS], "long": [t["function"]["name"] for t in LONG_TOOLS]},
            "unchanged_supervision_checkpoint_files_verified": len(checkpoint["sha256"]),
            "future_supervision_reserve_sha256_verified": True}
    put(OUT / "results.json", full)
    put(OUT / "blinded-review.json", audit)
    with (OUT / "receipts.jsonl").open("w", encoding="utf8", newline="\n") as f:
        for r in sorted(receipts, key=lambda r: (r["study"], r["arm"], r["id"])):
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
    print("Verified", len(rows), "project receipts;", len(primary), "+", len(diagnostics), "matched initial requests per model.", flush=True)
    print("Short tools:", full["tools"]["short"], "cost:", metering["total_usd"], flush=True)


def public_math():
    lock = read(OUT / "public-math-lock.json")
    ids = lock["six_preselected_ids"]
    opus = read(OUT / "archived-math-scores.json")
    gpt5 = read(OUT / "archived-gpt5-math.json")
    tasks = read(HERE / "archives/math-tasks.json")
    rows = []
    for name in ids:
        q = read(HERE / "runs/public_math/qwen" / (name + ".json"))
        assert q["prompt_sha256"] == tasks[name]["prompt_sha256"] == sha(tasks[name]["prompt"])
        assert q["integer_key"] == tasks[name]["answer"]
        row = {"id": name, "prompt_sha256": q["prompt_sha256"], "key": q["integer_key"], "qwen": {
            "correct": q["correct"], "finish": q["finish"], "integer": q["parsed"], "parse": q["parse_method"],
            "seconds": q["seconds"], "usage": q["usage"]}}
        for label, collection in (("opus4", opus), ("gpt5", gpt5)):
            draws = sorted(collection[name], key=lambda x: x["draw"])
            assert [d["draw"] for d in draws] == [0, 1, 2, 3]
            row[label] = {"index_zero_correct": draws[0]["correct"], "correct_draws": sum(d["correct"] for d in draws),
                          "draws": len(draws)}
            if label == "gpt5":
                assert draws[0]["same_archived_user_text"]
                comparable = [d for d in draws if d["same_archived_user_text"]]
                row[label]["same_user_text_draws"] = len(comparable)
                row[label]["correct_on_same_user_text"] = sum(d["correct"] for d in comparable)
        rows.append(row)
    scores = {"qwen_one_per_item": sum(r["qwen"]["correct"] for r in rows)}
    for label in ("opus4", "gpt5"):
        scores[label + "_first_of_four"] = sum(r[label]["index_zero_correct"] for r in rows)
        scores[label + "_correct_of_24"] = sum(r[label]["correct_draws"] for r in rows)
    scores["gpt5_matchable_attempts"] = sum(r["gpt5"]["same_user_text_draws"] for r in rows)
    scores["gpt5_correct_matchable_attempts"] = sum(r["gpt5"]["correct_on_same_user_text"] for r in rows)
    put(OUT / "public-comparison.json", {"competition": "MathArena / AIME 2025", "scores": scores,
        "rows": rows, "identical_public_user_text_in_all_six_first_index_comparisons": True,
        "source_lock": "public-math-lock.json", "source_score_references": ["archived-math-scores.json", "archived-gpt5-math.json"],
        "caveats": "Public problems with possible prior exposure. Four also appear in the nine-item December 8 slice (earlier-aime-reference.json). One Qwen draw per item. IDs ordered lexically before sampling. First indexed archived draw is independent of correctness. Elapsed time only measured locally. GPT-5 problem 28, attempt index 3 has a date and log ID in the published user_message in place of the problem. Its recorded correct result is included only in the raw 24-draw statistic."})
    print("Public same-item math:", scores, flush=True)


if __name__ == "__main__":
    import sys
    if "math" in sys.argv[1:]:
        public_math()
    else:
        build()
