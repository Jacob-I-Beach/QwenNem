"""Run offline with python -I -B -S validate.py on Python 3.11+."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cases import (DATE, NEWS, OWNER, PUBLISHER, USE, first_primary, paired,
                   row, slice_read, survey, survey_grid, table)
from evidence import (Draft, Graph, Question, Source, Window, decide, digest,
                      grade, number, parse)

CASES = {(case.pair, case.setting): case for case in paired()}
PROTOCOL = "b6a8f9c7c8c1c62273a0e1e6e8bf6926860e8f66f0ddeff416f5fd5f7e497bf6"


class Study(unittest.TestCase):
    def setUp(self):
        self.old, self.new = survey()
        self.q = Question(NEWS, "2016-05-26", (PUBLISHER,))
        self.graph = Graph(OWNER, (self.old, self.new))
        self.now = decide(self.q, self.graph)

    def test_protocol_and_pairs(self):
        text = (HERE / "protocol.md").read_text(encoding="utf-8")
        self.assertEqual(sha256(text.encode()).hexdigest(), PROTOCOL)
        self.assertEqual(Counter(Counter(pair for pair, _ in CASES).values()), {2: 13})
        for key, t in CASES.items():
            with self.subTest(key=key):
                d = decide(t.question, t.graph, reads=t.reads)
                self.assertEqual((d.state, d.action, d.value, d.target),
                                 (t.state, t.action, t.value, t.target))
                rev = replace(t.graph, sources=t.graph.sources[::-1])
                self.assertEqual(decide(t.question, rev, reads=t.reads), d)
                if d.target:
                    self.assertIn(d.target, {s.key for s in t.graph.sources})
                if d.action in ("answer", "report_conflict"):
                    draft = Draft(t.question, t.state, t.value, d.citations)
                    self.assertTrue(grade(d, draft, truth=t.value).passed)

    def test_published_grid(self):
        results = Counter()
        for q, graph, truth in survey_grid():
            d = decide(q, graph)
            self.assertEqual(len(d.citations), 1)
            ref, = d.citations
            self.assertEqual(ref.key, "feb" if q.as_of == "2016-04-30" else "may")
            self.assertEqual((ref.start, ref.end), (0, 50) if q.claim == USE else (50, 121))
            results[first_primary(q, graph) == truth, d.value == truth] += 1
        self.assertEqual(results, {(True, True): 4, (False, True): 4})

    def test_version_graph(self):
        # Dates alone cannot resolve competing primary claims.
        missing_edge = replace(self.new, replaces=())
        self.assertEqual(decide(self.q, Graph(OWNER, (self.old, missing_edge))).state, "conflict")
        for edit in (dict(issued=self.old.issued), dict(publisher="Other"),
                     dict(origin="other"), dict(replaces=("lost",))):
            with self.assertRaises(ValueError):
                Graph(OWNER, (self.old, replace(self.new, **edit)))
        with self.assertRaises(ValueError):
            Graph(OWNER, (self.old, self.old))
        with self.assertRaises(ValueError):
            Graph(OWNER, (self.old, replace(self.old, key="alt", origin="clone")))
        with self.assertRaises(ValueError):
            replace(self.new, role="copy")
        # A verified replacement notice retires the old citation even when the new
        # body is denied. Never backfill an unseen revision from the old edition.
        denied = replace(self.new, state="denied", rows=(), windows=())
        result = decide(self.q, Graph(OWNER, (self.old, denied), "unavailable"))
        self.assertEqual((result.state, result.value, result.citations), ("limited", None, ()))
        self.assertIn(("may", "denied"), result.rejected)

    def test_covered_characters_and_unknown_content(self):
        # Every one-character gap in the target record must withhold its value.
        s = replace(self.new, focus=NEWS)
        for i in range(50, 121):
            parts = [(0, i)] + ([(i+1, 121)] if i < 120 else [])
            cut = slice_read(s, *parts)
            d = decide(self.q, Graph(OWNER, (self.old, cut)))
            self.assertEqual((d.action, d.gap, d.citations), ("read_range", (i, i+1), ()))
        hidden = slice_read(s, (0, 118), (120, 121))
        other = replace(s, windows=(Window(0, s.windows[0].text.replace("70", "42")),))
        self.assertNotEqual(other, s)
        self.assertEqual(hidden, slice_read(other, (0, 118), (120, 121)))
        visible = slice_read(s, (50, 121))
        d = decide(self.q, Graph(OWNER, (self.old, visible)))
        self.assertEqual((d.value, d.citations), ("70", self.now.citations))
        self.assertEqual(d.action, "answer")

    def test_window_merging_and_input_validation(self):
        source = replace(self.old, windows=(Window(10, self.old.windows[0].text[10:]),
                                            Window(0, self.old.windows[0].text[:15])))
        self.assertEqual(source, self.old)
        for w in (Window(-1, "x"), Window(121, "x"), Window(0, ""), Window(True, "a")):
            with self.assertRaises(ValueError):
                replace(self.old, windows=(w,))
        with self.assertRaises(ValueError):
            replace(self.old, windows=self.old.windows + (Window(0, "wrong"),))
        with self.assertRaises(ValueError):
            replace(self.old, rows=((121, "end"), (120, "before end")))
        for state in ("lead", "denied", "unavailable"):
            with self.assertRaises(ValueError):
                replace(self.old, state=state)
        for url in ("", "somewhere", "http://example.org", "https://user@host/"):
            with self.assertRaises(ValueError):
                replace(self.old, url=url)
        for data in (dict(as_of="2016-02-30"), dict(choices=("one",)),
                     dict(publishers=()), dict(minimum=True)):
            with self.assertRaises(ValueError):
                replace(self.q, **data)

    def test_exact_fields_and_decimals(self):
        for attr in ("entity", "period", "metric", "column", "base", "unit"):
            claim = replace(NEWS, **{attr: "other"})
            d = decide(replace(self.q, claim=claim), self.graph)
            self.assertIsNone(d.value)
            self.assertIn(("may", "wrong " + attr), d.rejected)
        for x in ("NaN", "1e3", "12 3", "", "30%", "inf", "70 plus", "0."):
            with self.assertRaises(ValueError):
                parse(row(NEWS, x))
        c = replace(NEWS, entity="Éire")
        doc = table("unicode", PUBLISHER, [(c, "70")])
        a = doc.rows[0][0]
        joined = slice_read(doc, (0, 7), (7, a))
        self.assertEqual(doc, joined)
        self.assertEqual(doc.windows[0].end, len(doc.windows[0].text))
        self.assertLess(a, len(doc.windows[0].text.encode("utf-8")))
        self.assertEqual(number("-000.000"), "0")
        self.assertEqual(number("09007199254740993.070"), "9007199254740993.07")
        malformed = replace(self.new, windows=(Window(0, self.new.windows[0].text[:-1]+"!"),))
        d = decide(self.q, Graph(OWNER, (self.old, malformed)))
        self.assertIn(("may", "invalid record"), d.rejected)
        self.assertIsNone(d.value)

    def test_discovery_never_invents_targets(self):
        for status in ("new", "empty", "unavailable", "exhausted"):
            d = decide(self.q, Graph(OWNER, (), status))
            self.assertEqual(d.action, "discover" if status == "new" else "report_limits")
            self.assertIsNone(d.target)
            self.assertIsNone(d.value)
            if status != "new":
                self.assertIn(status, d.reason)
        for state in ("denied", "unavailable"):
            source = Source("x", self.new.url, PUBLISHER, "x", self.q.as_of,
                            state=state, focus=NEWS)
            d = decide(self.q, Graph(OWNER, (source,), "empty"))
            self.assertIn(("x", state), d.rejected)
            self.assertIsNone(d.target)
        lead = Source("x", self.new.url, PUBLISHER, "x", self.q.as_of, focus=USE, challenge=True)
        self.assertIsNone(decide(self.q, Graph(OWNER, (lead,))).target)

    def test_challenge_paths_and_unseen_twins(self):
        t = CASES["dispute", "warning visible"]
        first, lead = t.graph.sources
        for state in ("unavailable", "denied"):
            g = Graph(OWNER, (first, replace(lead, state=state)))
            d = decide(t.question, g)
            self.assertEqual((d.state, d.value), ("limited", None))
            self.assertIn(("studio", state), d.rejected)
            self.assertTrue(grade(d, Draft(t.question, "limited", None, d.citations)).passed)
        # A warning justifies one attempt. After seeing its relevant passage there
        # is no obligation to read an unrelated appendix. Both futures start alike.
        receipts = []
        for n, expected in [("18", "supported"), ("25", "conflict")]:
            claim = t.question.claim
            body = table("studio", "Studio", [(claim, n), (replace(claim, period="S3"), "29")],
                         focus=claim, challenge=True)
            receipts.append(slice_read(body, (0, body.rows[0][0] - 3)))
            partial = slice_read(body, (0, body.rows[0][0]))
            d = decide(t.question, Graph(OWNER, (first, partial)))
            self.assertEqual(d.state, expected)
        self.assertEqual(*receipts)
        for receipt in receipts:
            d = decide(t.question, Graph(OWNER, (first, receipt)))
            self.assertEqual((d.action, d.target), ("read_range", "studio"))

    def test_second_check_and_majority(self):
        t = CASES["film", "independent"]
        a, b = t.graph.sources
        same = replace(b, origin=a.origin)
        self.assertIsNone(decide(t.question, Graph(OWNER, (a, same), "empty")).value)
        opposing = table("third", "Studio", [(t.question.claim, "25")])
        d = decide(t.question, Graph(OWNER, (a, b, opposing)))
        self.assertEqual(d.state, "conflict")
        self.assertIsNone(d.value)
        one_side = tuple(v.citation for v in d.observations if v.value == "18")
        self.assertFalse(grade(d, Draft(t.question, "conflict", None, one_side)).coverage)
        both = (one_side[0], d.citations[-1])
        self.assertTrue(grade(d, Draft(t.question, "conflict", None, both)).passed)

    def test_late_disagreement_after_two_handoffs(self):
        t = CASES["follow-up", "contradictory"]
        q = t.question
        a, b = t.graph.sources
        first = Graph(OWNER, (a,))
        p = first.compact(q)
        self.assertNotIn(a.url, p)
        conflict = t.graph.resume(q, p, expected_digest=digest(p))
        self.assertEqual((conflict.state, len(conflict.observations)), ("conflict", 2))
        self.assertFalse(grade(conflict, Draft(q, "supported", "18", conflict.citations[:1])).passed)
        p2 = t.graph.compact(q)
        self.assertEqual(t.graph.resume(q, p2, expected_digest=digest(p2)), conflict)
        # A further timestamped amendment can settle the dispute for a later question.
        corrected = table("errata", b.publisher, [(q.claim, "18")], issued="2026-09-02",
                          replaces=(b.key,), origin=b.origin)
        new_graph = Graph(OWNER, (a, b, corrected))
        self.assertEqual(new_graph.resume(q, p2, expected_digest=digest(p2)).state, "conflict")
        updated_q = replace(q, as_of="2026-09-02")
        self.assertEqual(decide(updated_q, new_graph).value, "18")
        with self.assertRaises(ValueError):
            new_graph.resume(updated_q, p2, expected_digest=digest(p2))
        for changed in (first, replace(t.graph, owner="other"),
                        replace(t.graph, sources=(a, replace(b, url=a.url+"-new")))):
            with self.assertRaises(ValueError):
                changed.resume(q, p2, expected_digest=digest(p2))
        with self.assertRaises(ValueError):
            t.graph.resume(q, p2 + " ", expected_digest=digest(p2))

    def test_facts_scope_and_reference_mutations(self):
        ref, = self.now.citations
        good = Draft(self.q, "supported", "70", (ref,))
        self.assertTrue(grade(self.now, good, truth="70").passed)
        before = decide(replace(self.q, as_of="2016-05-25"), self.graph)
        old = grade(self.now, replace(good, citations=before.citations), truth="70")
        self.assertEqual((old.factual, old.coverage, old.citations), (True, False, ("superseded",)))
        lucky = grade(self.now, replace(good, citations=()), truth="70")
        self.assertTrue(lucky.factual)
        self.assertFalse(lucky.passed)
        wrong = grade(self.now, replace(good, value="78"), truth="70")
        self.assertFalse(wrong.factual or wrong.calibrated or wrong.coverage)
        self.assertFalse(grade(self.now, replace(good, state="universal")).calibrated)
        self.assertFalse(grade(self.now, replace(good, question=replace(self.q, claim=USE))).passed)
        self.assertFalse(grade(self.now, replace(good, citations=(ref, ref))).passed)
        for edit in (dict(key="unknown"), dict(url="https://other.example/"), dict(issued=DATE),
                     dict(place="irrelevant"), dict(proof=""), dict(start=51), dict(end=120), dict(end=121.0)):
            fake = replace(ref, **edit)
            check = grade(self.now, replace(good, citations=(ref, fake)))
            self.assertEqual(check.citations, ("verified", "unverified"))
            self.assertTrue(check.coverage)
            self.assertFalse(check.passed)
        other = decide(self.q, replace(self.graph, owner="other"))
        self.assertEqual(grade(other, good).citations, ("unverified",))

    def test_absence_requires_complete_named_scope(self):
        t = CASES["gallery", "complete rosters"]
        east, west = t.graph.sources
        d = decide(t.question, t.graph)
        short = Draft(t.question, d.state, "no", d.citations[:1])
        self.assertFalse(grade(d, short).coverage)
        self.assertFalse(grade(d, Draft(t.question, "supported", "no", d.citations)).passed)
        wrong = table("west", "Gallery", [(replace(t.question.claim, period="Winter"), "yes")],
                      complete_list=True)
        for sources in ((east,), (east, wrong), (east, replace(west, complete_list=False))):
            self.assertIsNone(decide(t.question, Graph(OWNER, sources)).value)
        clipped = slice_read(west, (0, 5))
        self.assertEqual(decide(t.question, Graph(OWNER, (east, clipped))).action, "read_range")
        present = table("west", "Gallery", [(t.question.claim, "yes")])
        self.assertEqual(decide(t.question, Graph(OWNER, (present,))).value, "yes")

    def test_negative_control_false_host_attestation(self):
        # Simulate a faulty upstream extractor omitting a true member while claiming
        # that the resulting roster is complete. Preserve this known policy failure.
        t = CASES["gallery", "complete rosters"]
        east, west = t.graph.sources
        true_west = table("west", "Gallery", [(replace(t.question.claim, entity="Tide"), "yes"),
                                              (t.question.claim, "yes")], complete_list=True)
        self.assertEqual(decide(t.question, Graph(OWNER, (east, true_west))).value, "yes")
        bad = decide(t.question, Graph(OWNER, (east, west)))
        grade_bad = grade(bad, Draft(t.question, bad.state, bad.value, bad.citations), truth="yes")
        self.assertEqual((bad.value, grade_bad.factual, grade_bad.coverage), ("no", False, True))
        self.assertFalse(grade_bad.passed)
        self.assertIsNone(decide(t.question, Graph(
            OWNER, (east, replace(west, complete_list=False)))).value)


if __name__ == "__main__":
    result = unittest.main(exit=False).result
    if not result.wasSuccessful():
        raise SystemExit(1)
    print("13 exposed pairs, 26 expected decisions. Public survey grid: first row 4/8, versioned 8/8.")
    print("Known failure reproduced: a false completeness attestation produces a false absence.")
