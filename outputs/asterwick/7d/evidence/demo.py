"""Show three decision traces with no network, model, credentials or writes."""
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import Graph, NEWS, OWNER, PUBLISHER, Question, paired, survey
from evidence import Draft, decide, digest, grade


def main():
    print("Pew survey, share getting news on Reddit among US adult Reddit users")
    old, revised = survey()
    graph = Graph(OWNER, (old, revised))
    q = Question(NEWS, "2016-04-30", (PUBLISHER,))
    before = decide(q, graph)
    q = replace(q, as_of="2016-05-26")
    after = decide(q, graph)
    for d in (before, after):
        ref, = d.citations
        print(f"  {d.question.as_of}  {d.value}%  {ref.place}  normalized [{ref.start},{ref.end})")
        print(f"    {ref.url}")
    for kind, refs in (("old", before.citations), ("current", after.citations)):
        answer = Draft(q, "supported", "70", refs)
        mark = grade(after, answer, truth="70")
        print(f"  Correct number with {kind} citation -> {mark.citations[0]}, pass={mark.passed}")

    cases = {(x.pair, x.setting): x for x in paired()}
    partial = cases["textiles", "one missing character"]
    r = decide(partial.question, partial.graph)
    print(f"\nInvented mill table -> {r.action} on {r.target} [{r.gap[0]},{r.gap[1]})")

    film = cases["follow-up", "contradictory"]
    base = Graph(OWNER, film.graph.sources[:1])
    pointer = base.compact(film.question)
    expected = digest(pointer)  # retain separately with the original host receipts
    update = film.graph.resume(film.question, pointer, expected_digest=expected)
    print(f"\nInvented film, first report -> {decide(film.question, base).value} seconds")
    print(f"  New records after handoff -> {update.action}")
    for v in update.observations:
        print(f"    {v.citation.key} gives {v.value} seconds")


if __name__ == "__main__":
    main()
