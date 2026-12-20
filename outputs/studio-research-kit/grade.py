"""Score a fixed synthetic Studio replay. Does not call a model or the web."""

from pathlib import Path
import json
import re
from urllib.parse import urlsplit, urlunsplit


def page(link):
    x = urlsplit(link.strip(").,; "))
    return urlunsplit((x.scheme, x.netloc.lower(), x.path.rstrip("/"), x.query, ""))


def grade(case, record):
    g = case["grade"]
    body = record["reply"]
    links = [page(u) for u in re.findall(r"https?://[^\s)>\]]+", body)]
    plain = (
        re.sub(r"https?://[^\s)>\]]+", "", body)
        .replace("**", "")
        .replace(chr(96), "")
        .casefold()
    )
    all_ok = all(t.casefold() in plain for t in g["all"])
    any_ok = not g["any"] or any(t.casefold() in plain for t in g["any"])
    excluded = [x for x in g["none"] if x.casefold() in plain]
    read_urls = set()
    for result in record["results"]:
        if result[0] in ("passages", "deep_article") and result[1]:
            read_urls.add(page(result[1]))
    ok_read = all(page(u) in read_urls for u in g["required_urls"])
    if case["id"] == "linked_bulletin":
        ok_read = ok_read and page(case["sources"][0]["url"]) in read_urls
    if g["tool"] == "forbidden":
        ok_read = not record["tools"]
    ok_links = all(page(u) in links for u in g["required_urls"])
    ok = bool(
        record["state"] == "completed" and all_ok and any_ok and ok_read and ok_links
    )
    return dict(
        id=case["id"],
        core_terms=bool(all_ok and any_ok),
        source_opened=ok_read,
        citation=ok_links,
        excluded=excluded,
        literal=bool(ok and not excluded),
        calls=len(record["tools"]),
        seconds=record["seconds"],
    )


def score(cases, records):
    keyed = {c["id"]: c for c in cases}
    return [grade(keyed[record["id"]], record) for record in records]


if __name__ == "__main__":
    path = Path(__file__).resolve().parent
    cases = json.loads((path / "manifest.json").read_text(encoding="utf8"))["cases"]
    import sys

    base = Path(sys.argv[1]) if len(sys.argv) > 1 else path
    for run in ("original", "candidate", "repeated"):
        if not (base / (run + ".jsonl")).exists():
            continue
        records = [
            json.loads(line)
            for line in (base / (run + ".jsonl"))
            .read_text(encoding="utf8")
            .splitlines()
        ]
        print(run, score(cases, records))
