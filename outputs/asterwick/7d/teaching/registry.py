"""Counts only. No historical example is admitted to the new teaching pool."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from cases import digest
from packing import require


OUTPUTS = Path(__file__).resolve().parents[3]


def request_hash(text):
    return sha256(" ".join(text.lower().split()).encode("utf-8")).hexdigest()


def prior_views():
    root = OUTPUTS / "Qwen4-program" / "teaching-v1"
    manifest = json.loads((root / "manifest.json").read_bytes())

    def verified(name):
        data = (root / name).read_bytes()
        require(sha256(data).hexdigest() == manifest["files"][name], "teaching-v1 changed")
        return [json.loads(line) for line in data.splitlines()]

    catalog, decisions = verified("catalog.jsonl"), verified("decisions.jsonl")
    index = {row["record_id"]: row for row in catalog}
    require(len(index) == len(catalog), "duplicate history id")
    archived = {h for row in catalog for h in row["request_sha256"]}
    for row in decisions:
        parent = index[row["record_id"]]
        require(request_hash(row["input"]["request"]) in parent["request_sha256"]
                and parent["row_sha256"] == row["source"]["row_sha256"], "lost parent")
    result = {"catalog_roles": dict(Counter(r["stage"] for r in catalog)),
              "catalog_request_hashes": len(archived),
              "linked_decisions": dict(Counter(r["split"] for r in decisions))}
    all_rows, conversations, sources = [], {}, {}
    for study, name in (("d1", "teaching"), ("d2", "lessons"), ("d3", "course")):
        data = (OUTPUTS / "studio-engine-kit" / study / (name + ".json")).read_bytes()
        doc = json.loads(data)
        rows = doc if study == "d1" else doc["rows"]
        all_rows.extend(rows)
        conversations[study] = {digest(r["messages"]) for r in rows}
        sources[study] = {"rows": len(rows), "sha256": sha256(data).hexdigest()}
    prompts = {request_hash(m["content"]) for row in all_rows for m in row["messages"] if m["role"] == "user"}
    result["d1_d3"] = dict(sources=sources, occurrences=len(all_rows), user_requests=len(prompts),
                           conversations=len(set.union(*conversations.values())),
                           including_client_ordered_tools=len({digest([r["messages"], r["tools"]]) for r in all_rows}),
                           d2_d3_shared=len(conversations["d2"] & conversations["d3"]))
    return result, archived | prompts


def check_splits(rows, archived):
    """Quarantine collisions by family, normalized question, and operation vocabulary."""
    labels = {}
    prompts = set()
    for key, case in rows.items():
        request = request_hash(case.request)
        require(request not in archived, "historical request")
        require(key.split("/")[0] == case.family, "family mismatch")
        for label in [("family", case.family), ("request", request), *(("tool", op) for op in case.menu)]:
            require(labels.setdefault(label, case.split) == case.split, "split overlap")
        prompts.add(request)
    return dict(families=len({r.family for r in rows.values()}), premises=len(rows),
                distinct_user_requests=len(prompts), historical_request_hits=0)
