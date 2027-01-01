"""Render paired, validated return measurements as a self-contained offline report."""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import recovery

VIEW = ROOT / "outputs/asterwick/7c/index.html"
MARKER = re.compile(r'(<script id="readings" type="application/json">)(.*?)(</script>)', re.S)


def paired(plain, interrupted, name, *, strict=True):
    a, b = (item["run"] for item in (plain, interrupted))
    try:
        cost = recovery.compare(a, b)["extra_followup_ms"]
        note = "" if cost is not None else "A reply failed the exact check."
    except ValueError as error:
        if strict:
            raise
        cost, note = None, str(error)
    def series(item):
        run = item["run"]
        stats = recovery.summarize(run)
        def row(r):
            exact, relaxed = recovery.grade(r)
            return dict(step=r["step"], ms=r["wall_ms"], expected=r["expected"],
                        code=r["code"], exact=exact, normalized=relaxed,
                        prompt=r["prompt"], cached=r["cached"])
        return dict(**stats, ready=item.get("ready_ms"), steps=list(map(row, run["records"])))
    return dict(name=name, family=a["config"]["family"], size=a["config"]["rows"],
                cost=cost, note=note, plain=series(plain), interrupted=series(interrupted))


def insert(template, data):
    if len(MARKER.findall(template)) != 1:
        raise ValueError("Unexpected template")
    packed = json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    return MARKER.sub(lambda m: m[1] + packed + m[3], template)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plain", type=Path)
    parser.add_argument("interrupted", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.suffix.lower() != ".html" or args.out.exists():
        parser.error("Use a new .html path")
    pair = paired(*[{"run": json.loads(f.read_bytes())} for f in (args.plain, args.interrupted)], "My server")
    html = insert(VIEW.read_text("utf-8"), {"local": True, "pairs": [pair]})
    with args.out.open("x", encoding="utf-8") as stream:
        stream.write(html)
    print("Offline report written", args.out)


if __name__ == "__main__":
    main()
