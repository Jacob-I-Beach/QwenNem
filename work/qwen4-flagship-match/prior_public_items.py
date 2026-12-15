"""Link the already tested December 8 AIME problem IDs to later-found public score rows."""
from archives import mathdb
from projects import HERE, OUT, ROOT
from run import read, put, sha


def collect():
    lock = read(OUT / "public-math-lock.json")
    old = ROOT / "work/qwen4-eval/data"
    original = {v["id"]: v for v in read(old / "tasks.json") if v["suite"] == "math"}
    scores = {v["id"]: v["scores"] for v in read(old / "scored.json") if v["suite"] == "math"}
    assert len(original) == len(scores) == 9
    rows = []
    local_ids = set(lock["six_preselected_ids"])
    with mathdb() as db:
        for old_name, task in original.items():
            part, number = old_name.split(":")[1].split("-")
            ident = str(int(number) + (15 if part == "II" else 0))
            [(body, gold)] = db.execute("SELECT problem,answer FROM read_parquet(?) WHERE problem_idx=?",
                                        [lock["questions"]["url"], ident]).fetchall()
            assert int(gold) == int(task["expected"])
            result = {"december_8_id": old_name, "matharena_id": ident,
                      "december_8_user_sha256": sha(task["prompt"]), "matharena_problem_sha256": sha(body),
                      "key": int(gold), "also_in_six_item_run": ident in local_ids,
                      "qwen_high": scores[old_name]["qwen_on"]["pass"], "qwen_off": scores[old_name]["qwen_off"]["pass"],
                      "gpt41_index_zero": scores[old_name]["gpt41_first"]["pass"],
                      "gpt4o_index_zero": scores[old_name]["gpt4o_math_first"]["pass"]}
            for model, label in (("anthropic/claude-opus-4", "opus4"), ("openai/gpt-5", "gpt5")):
                draws = db.execute(
                    "SELECT idx_answer, gold_answer, correct FROM read_parquet(?) "
                    "WHERE problem_idx=? AND model_config=? ORDER BY idx_answer",
                    [lock["outputs"]["url"], ident, model]).fetchall()
                assert [idx for idx, _, _ in draws] == list(range(4))
                assert all(type(ok) is bool and int(key) == int(gold) for _, key, ok in draws)
                result[label + "_index_zero"] = draws[0][2]
                result[label + "_correct_of_four"] = sum(ok for _, _, ok in draws)
            rows.append(result)
    totals = {column: sum(row[column] for row in rows) for column in
              ("qwen_high", "qwen_off", "gpt41_index_zero", "gpt4o_index_zero", "gpt5_index_zero", "opus4_index_zero",
               "gpt5_correct_of_four", "opus4_correct_of_four")}
    out = {"comparison": "The December 8 nine-item AIME slice, using its original immutable membership and saved Qwen attempts.",
           "qualification": "Same official contest, part, problem numbers and integer keys. Source transcriptions and prompt instructions differ. This comparison matches the problems, not the literal prompts or generation budgets.",
           "six_item_overlap": sorted((r["matharena_id"] for r in rows if r["also_in_six_item_run"]), key=int),
           "source_lock": "public-math-lock.json", "totals": totals, "rows": rows}
    put(OUT / "earlier-aime-reference.json", out)
    print("Earlier nine", totals, "overlap", out["six_item_overlap"])


if __name__ == "__main__":
    collect()
