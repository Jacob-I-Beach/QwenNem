"""Post-hoc, CPU-only replay of an observable retry rule, with both attempts charged."""
from projects import HERE, OUT
from run import put, read


def generated(run):
    return sum(call["usage"].get("completion_tokens", 0) for call in run["api"])


def calculate():
    protocol = read(OUT / "protocol.json")
    case_rows = read(OUT / "results.json")["case_rows"]
    grade = {(r["condition"], r["id"]): r["complete"] for r in case_rows if r["arm"] == "qwen"}
    output = []
    for ident in protocol["order"]:
        first = read(HERE / "runs/primary/qwen" / (ident + ".json"))
        limit = first["wall_budget_s"]
        retry = (first["stop"] == "length" and first["elapsed_s"] < limit and
                 not first["user_interventions"] and not first["changes"] and
                 not any(e.get("mutation") for e in first["events"]))
        elapsed = first["elapsed_s"]
        tokens = generated(first)
        completed = grade["primary", ident]
        if retry:
            extra = read(HERE / "runs/full_headroom/qwen" / (ident + ".json"))
            assert not extra.get("reused_from")
            assert extra["initial_file_hashes"] == first["initial_file_hashes"]
            assert extra["api"][0]["common_payload_sha256"] == first["api"][0]["common_payload_sha256"]
            elapsed += extra["elapsed_s"]
            tokens += generated(extra)
            completed = elapsed <= limit and grade["full_headroom", ident]
        output.append({"id": ident, "first_stop": first["stop"], "retried": retry, "retry_from_start": retry,
                       "elapsed_s_charged": round(elapsed, 3), "budget_s": limit,
                       "complete_by_budget": completed, "generated_tokens_charged": tokens})
    total = round(sum(r["elapsed_s_charged"] for r in output), 3)
    complete = sum(r["complete_by_budget"] for r in output)
    report = {"scope": "Exploratory replay on the same projects used to discover the rule. The wider attempts were recorded separately. No new inference or changes to the daily app.",
              "rule": "On a length stop with time left, if no mutating tool ran and no user question was asked, try once from the original files with the wider cap. Honor the original wall deadline including the first attempt. The wider per-call output allowance is part of the proposed policy.",
              "first_attempts": len(output), "fully_completed": complete, "elapsed_s": total,
              "correct_per_minute": round(60 * complete / total, 4),
              "generated_tokens": sum(r["generated_tokens_charged"] for r in output),
              "caveats": "Historical wall times approximate serial runs. Warm cache, system load, app startup and stochastic generation can differ. The rule was chosen after seeing outcomes. Needs a prospective whole-project test before adoption.",
              "rows": output}
    put(OUT / "retry-replay.json", report)
    print(complete, "completed in", total, "s;", report["correct_per_minute"], "per minute")


if __name__ == "__main__":
    calculate()
