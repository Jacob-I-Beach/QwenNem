"""Run beside manifest.json after extracting the study bundle. Uses only the Python standard library."""
import gzip
import hashlib
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main(folder):
    for name, digest in read(folder / "manifest.json").items():
        assert sha((folder / name).read_bytes()) == digest, name
    public = folder / "results"
    protocol = read(public / "protocol.json")
    projects = folder / "projects"
    assert sha((projects / "cases.json").read_bytes()) == protocol["casefile_sha256"]
    for name, values in protocol["archives"].items():
        assert sha(gzip.decompress((projects / (name + ".txt.gz")).read_bytes())) == values["archive_sha256"]
    for name, digest in protocol["code_sha256"].items():
        assert sha((folder / "drivers" / name).read_bytes()) == digest
    receipts = [json.loads(line) for line in (public / "receipts.jsonl").read_text(encoding="utf8").splitlines()]
    results = read(public / "results.json")
    assert len(receipts) == len(results["case_rows"]) == 98
    for mode, order in (("primary", protocol["order"]), ("evidence", protocol["diagnostic_cases"])):
        for ident in order:
            job = [r for r in receipts if r["study"] == mode and r["id"] == ident]
            assert {r["arm"] for r in job} == {"qwen", "gpt41", "gpt5"}
            assert len(job) == 3
            assert len({r["provider_requests"][0]["common_payload_sha256"] for r in job}) == 1
            assert all(r["initial_file_hashes"] == job[0]["initial_file_hashes"] for r in job)
    for mode, arms in results["counts"].items():
        for arm, summary in arms.items():
            rs = [r for r in receipts if r["study"] == mode and r["arm"] == arm]
            assert len(rs) == summary["attempted"]
            assert sum(r["grade"]["complete"] for r in rs) == summary["fully_completed"]
    local_archive = {r["id"]: r for r in receipts if r["arm"] == "qwen" and r["study"] == "primary"
                     and r["id"].startswith("commission-archive")}
    release = local_archive["commission-archive-1"]
    hold = local_archive["commission-archive-2"]
    assert release["final_files_changed"] == {"panels/elm.cfg": "sleeves=18\noperator=night\n"}
    assert set(release["terminal_source_ids"]) == {"JN-64", "MT-28", "EV-93"}
    assert hold["final_files_changed"] == {} and hold["terminal_edits"] == []
    assert set(hold["terminal_source_ids"]) == {"QN-57", "TK-82", "GF-24"}
    math = read(public / "public-comparison.json")
    assert all(r["qwen"]["integer"] == r["key"] and r["qwen"]["finish"] == "stop" for r in math["rows"])
    earlier = read(public / "earlier-aime-reference.json")
    assert len(set(earlier["six_item_overlap"])) == 4
    retry = read(public / "retry-replay.json")
    assert sum(r["complete_by_budget"] for r in retry["rows"]) == retry["fully_completed"]
    assert all(r["elapsed_s_charged"] <= r["budget_s"] for r in retry["rows"])
    print("All artifact hashes, 98 receipts, shared inputs, two local archive actions and published score totals verified.")


if __name__ == "__main__":
    main(Path(__file__).resolve().parent)
