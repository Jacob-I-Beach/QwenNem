"""Display a private, manually screened pair of real attempts. No files are written."""
import argparse
import json
from pathlib import Path
import re
from secrets import randbelow
import sys


CHECKOUT = Path(__file__).resolve().parents[4]


def printable(text):
    return (type(text) is str and bool(text.strip()) and len(text) <= 16000
            and all(ch.isprintable() or ch == "\n" for ch in text))


def unique(items):
    data = dict(items)
    if len(data) != len(items):
        raise ValueError("ambiguous consent or metadata")
    return data


def check_pair(pair):
    if not isinstance(pair, dict) or any(pair.get(k) is not True for k in (
            "opt_in", "redacted", "observed_attempts", "competing_outcomes")):
        raise ValueError("missing consent or evidence attestation")
    if not printable(pair["request"]) or not re.fullmatch("[A-Za-z0-9_-]{4,48}", pair["ticket"]):
        raise ValueError("bad display")
    left, right = pair["attempts"]
    for row in (left, right):
        if not all(re.fullmatch("[a-f0-9]{64}", row[k]) for k in ("prefix", "budget", "receipt")):
            raise ValueError("invalid fingerprint")
        if not printable(row["display"]):
            raise ValueError("bad display")
    if (left["prefix"] != right["prefix"] or left["budget"] != right["budget"]
            or left["receipt"] == right["receipt"] or left["display"].strip() == right["display"].strip()):
        raise ValueError("unmatched or duplicate attempts")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, help="local pair outside the checkout")
    args = parser.parse_args()
    if not args.review:
        parser.print_help()
        return
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        parser.error("Review requires a private interactive terminal.")
    try:
        path = args.review.resolve(strict=True)
        if path.is_relative_to(CHECKOUT) or not path.is_file() or path.stat().st_size > 200000:
            raise ValueError
        pair = json.loads(path.read_bytes(), object_pairs_hook=unique)
        check_pair(pair)
        previous = pair.get("previous_first")
        if previous is not None and (type(previous) is not int or previous not in (0, 1)):
            raise ValueError
    except (TypeError, ValueError, KeyError, OSError, RecursionError):
        parser.error("Review unavailable. Check location, consent, evidence and matching.")
    first = randbelow(2) if previous is None else 1 - previous
    try:
        print("\nRequest\n", pair["request"], sep="")
        for name, slot in (("A", first), ("B", 1 - first)):
            print("\n", name, "\n", pair["attempts"][slot]["display"], sep="")
        print("\nWhich result would you use?")
        choice = input("A / B / tie / both poor / unable to judge / Enter to skip\n").strip().lower()
        if choice not in ("a", "b", "tie", "both poor", "unable to judge"):
            return
        reason = input("What was the first difference that mattered? (optional)\n").strip()
        if input("Display this ballot in terminal history? Type yes to confirm.\n").strip() != "yes":
            return
        print(json.dumps(dict(ticket=pair["ticket"], first=first, choice=choice, reason=reason,
                              reverse=previous is not None, source="human", version=1)))
    except (EOFError, KeyboardInterrupt):
        return


if __name__ == "__main__":
    main()
