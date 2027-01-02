"""Offline regression tests. Every identity, byte string and capacity is invented."""
import hashlib
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from onboarding import (Entry, Envelope, Host, Pin, Plan, Profile, Readiness,
                        Request, Result, Session, Snapshot, Space, discover, finish, plan)
sys.path.pop(0)


def pin(data):
    return Pin(len(data), hashlib.sha256(data).hexdigest())


OLD = Profile("demo-a1", "fixture/A@1", "Q4", (pin(b"old"),), None,
              "tokenizer-a", "template-a", "runtime-1", 4096, "tools-1")
NEW = replace(OLD, key="demo-a2", source="fixture/A@2",
              weights=(pin(b"new1"), pin(b"new2")), projector=pin(b"eyes"))
OTHER = replace(OLD, key="demo-b", source="fixture/B@1", weights=(pin(b"b"),),
                tokenizer="tokenizer-b", template="template-b", tools="tools-2")
RULES = (Entry(OLD), Entry(NEW, replaces=OLD.key), Entry(OTHER))
ALL = (OLD, NEW, OTHER)
MENU = discover(RULES, ALL, OLD.key)
SESSION = Session("book", 4, OLD.key, OLD)
SMALL = Host("fixture-8G-32G+driver-a+app-a", "split-v1")
LARGE = Host("fixture-24G-64G+driver-b+app-a", "resident-v1")
ASK = Request(NEW.key, "replace", 4096, True, "tools-1")
BOUND = Envelope(SMALL, ASK, NEW, None, Space(6000, 9200, 9600, 1300))
FREE = Snapshot("try-1", SMALL, None, Space(6400, 10000, 11000, 1500))
PROBE = Readiness("try-1", "candidate", NEW, SMALL, True)
RESTORED = Readiness("try-1", "restore", OLD, SMALL, True)


def offer(menu=MENU, session=SESSION, host=SMALL, request=ASK, bound=BOUND, free=FREE):
    return plan(menu, "try-1", session, host, request, bound, free)


def walkthrough():
    """Render a fixed example using the same synthetic inputs as the tests."""
    blank = discover(RULES, (), None)
    yield "Empty model folder", offer(blank).status
    yield "Successor found", ", ".join(MENU.upgrades)
    yield "No choice yet", offer(request=replace(ASK, target=None)).status
    low = replace(FREE, free=FREE.free._replace(commit=500))
    yield "Host commit under pressure", offer(free=low).status
    staged = offer()
    yield "Capacity rechecked", staged.status
    for action, probe, prior in (("New model fails, old returns", None, RESTORED),
                                 ("Both checks fail", None, None),
                                 ("New model passes", PROBE, None)):
        result = finish(staged.trial, SESSION, SMALL, MENU, probe, prior)
        yield action, (f"{result.status} | saved {result.saved} | "
                       f"serving {result.serving or 'unconfirmed'}")


class Onboarding(unittest.TestCase):
    def test_no_models_or_unknown_family(self):
        for items in ((), (replace(OLD, key="unlisted"),)):
            menu = discover(RULES, items, None)
            self.assertEqual(offer(menu), Plan("setup"))
            self.assertEqual(bool(menu.issues), bool(items))

    def test_new_install_detects_upgrade_without_selecting_it(self):
        before = discover(RULES, (OLD,), OLD.key)
        self.assertEqual(before.upgrades, ())
        self.assertEqual(MENU.upgrades, (NEW.key,))
        self.assertEqual(MENU, discover(RULES, tuple(reversed(ALL)), OLD.key))
        for menu in (before, MENU):
            self.assertEqual(offer(menu, request=replace(ASK, target=None)), Plan("choose"))
        self.assertEqual(offer(before), Plan("unavailable"))
        self.assertEqual(SESSION.saved, OLD.key)
        self.assertEqual(dict(walkthrough())["Both checks fail"],
                         "paused | saved demo-a1 | serving unconfirmed")

    def test_missing_saved_model_cannot_select_substitute(self):
        menu = discover(RULES, (OTHER,), OLD.key)
        self.assertEqual(menu.upgrades, ())
        self.assertEqual(offer(menu, request=replace(ASK, target=OLD.key)), Plan("unavailable"))
        self.assertEqual(offer(menu, request=replace(ASK, target=None)), Plan("choose"))

    def test_exact_identity_required(self):
        variants = (dict(weights=NEW.weights[:1]), dict(weights=NEW.weights[::-1]),
                    dict(weights=(pin(b"nEw1"), NEW.weights[1])), dict(quant="Q5"),
                    dict(source=OLD.source), dict(projector=None), dict(projector=pin(b"oops")),
                    dict(template="legacy"), dict(tokenizer="other"),
                    dict(worker="runtime-2"), dict(context=8192), dict(tools="tools-9"))
        for change in variants:
            with self.subTest(change=change):
                menu = discover(RULES, (OLD, replace(NEW, **change)), OLD.key)
                self.assertEqual(menu.issues, ((NEW.key, "mismatch"),))
                self.assertEqual(menu.upgrades, ())
                self.assertEqual(offer(menu), Plan("unavailable"))

    def test_withheld_and_duplicate_profiles(self):
        for rules, items in ((RULES + (Entry(NEW),), ALL), (RULES, ALL + (NEW,)),
                             ((Entry(NEW, enabled=False), Entry(OLD)), (NEW, OLD))):
            self.assertEqual(offer(discover(rules, items, OLD.key)), Plan("unavailable"))

    def test_workload_capabilities(self):
        for change in (dict(mode="auto"), dict(target=OLD.key), dict(tools="tools-2"),
                       dict(context=8192), dict(vision=1)):
            self.assertEqual(offer(request=replace(ASK, **change)), Plan("unsupported"))

    def test_a_bigger_device_still_needs_its_own_evidence(self):
        free = replace(FREE, host=LARGE, free=Space(22528, 42000, 45000, 12000))
        for bound in (None, BOUND, replace(BOUND, candidate=OLD)):
            self.assertEqual(offer(host=LARGE, bound=bound, free=free), Plan("qualification-needed"))
        large = Envelope(LARGE, ASK, NEW, None, Space(16000, 6000, 7000, 2500))
        self.assertEqual(offer(host=LARGE, bound=large, free=free).status, "trial-only")
        self.assertEqual(offer(host=replace(SMALL, configuration="split-v2")),
                         Plan("qualification-needed"))

    def test_all_four_limits_are_independent(self):
        self.assertEqual(offer(free=replace(FREE, free=BOUND.peak)).status, "trial-only")
        for key, n in BOUND.peak._asdict().items():
            low = FREE.free._replace(**{key: n - 1})
            self.assertEqual(offer(free=replace(FREE, free=low)), Plan("pressure-" + key))
        for bad in (-1, True, float("nan"), None):
            self.assertEqual(offer(free=replace(FREE, free=FREE.free._replace(vram=bad))),
                             Plan("invalid-capacity"))

    def test_replace_needs_fresh_post_retirement_snapshot(self):
        for stale in (None, replace(FREE, retained=OLD), replace(FREE, host=LARGE),
                      replace(FREE, attempt="try-0")):
            self.assertEqual(offer(free=stale), Plan("remeasure"))

    def test_coexist_needs_evidence_for_that_exact_pair(self):
        both = replace(ASK, mode="coexist")
        joint = Envelope(SMALL, both, NEW, OLD, Space(6600, 9800, 10500, 1300))
        self.assertEqual(offer(request=both), Plan("qualification-needed"))
        self.assertEqual(offer(request=both, bound=joint), Plan("remeasure"))
        self.assertEqual(offer(request=both, bound=joint, free=replace(FREE, retained=OLD)),
                         Plan("pressure-vram"))
        self.assertEqual(offer(request=both, session=replace(SESSION, active=OTHER), bound=joint),
                         Plan("qualification-needed"))
        large = Envelope(LARGE, both, NEW, OLD, Space(14000, 6200, 8000, 1800))
        free = Snapshot("try-1", LARGE, OLD, Space(16000, 36000, 39000, 9000))
        self.assertEqual(offer(host=LARGE, request=both, bound=large, free=free).status,
                         "trial-only")

    def test_joint_activation_needs_both_profiles_still_present(self):
        pair = replace(ASK, mode="coexist")
        trial = offer(request=pair, bound=replace(BOUND, request=pair, retained=OLD),
                      free=replace(FREE, retained=OLD)).trial
        joint = replace(PROBE, retained=OLD)
        self.assertEqual(finish(trial, SESSION, SMALL, MENU, joint),
                         Result("selected", NEW.key, NEW.key))
        withdrawn = discover(RULES, (NEW,), OLD.key)
        for menu, probe in ((MENU, PROBE), (withdrawn, joint)):
            self.assertEqual(finish(trial, SESSION, SMALL, menu, probe),
                             Result("paused", OLD.key, None))

    def test_round_trip_with_different_templates_and_tool_schemas(self):
        current = SESSION
        for attempt, target in (("to-b", OTHER), ("back-to-a", OLD)):
            request = Request(target.key, "replace", 4096, False, target.tools)
            bound = Envelope(SMALL, request, target, None, Space(4100, 5000, 5400, 1000))
            trial = plan(MENU, attempt, current, SMALL, request, bound,
                         replace(FREE, attempt=attempt)).trial
            self.assertEqual(trial.prior.project, SESSION.project)
            probe = Readiness(attempt, "candidate", target, SMALL, True)
            answer = finish(trial, current, SMALL, MENU, probe)
            self.assertEqual(answer, Result("selected", target.key, target.key))
            current = replace(current, revision=current.revision + 1, active=target,
                              saved=answer.saved)
        self.assertEqual(current.saved, OLD.key)

    def test_saved_selection_and_running_worker_can_differ(self):
        prior = replace(SESSION, saved=OTHER.key)
        answer = finish(offer(session=prior).trial, prior, SMALL, MENU, None, RESTORED)
        self.assertEqual(answer, Result("restored", OTHER.key, OLD.key))

    def test_first_activation_and_explicit_selection(self):
        blank = Session("fresh", 1, None, None)
        trial = offer(session=blank).trial
        self.assertEqual(finish(trial, blank, SMALL, MENU, None), Result("paused", None, None))
        self.assertEqual(finish(trial, blank, SMALL, MENU, PROBE),
                         Result("selected", NEW.key, NEW.key))

    def test_failed_candidate_and_verified_rollback(self):
        for failed in (None, replace(PROBE, healthy=False), replace(PROBE, attempt="try-0"),
                       replace(PROBE, observed=OTHER), replace(PROBE, host=LARGE)):
            self.assertEqual(finish(offer().trial, SESSION, SMALL, MENU, failed, RESTORED),
                             Result("restored", OLD.key, OLD.key))

    def test_failed_restore_never_claims_the_old_worker_is_running(self):
        for rollback in (None, replace(RESTORED, phase="candidate"), replace(RESTORED, healthy=False),
                         replace(RESTORED, attempt="try-0"), replace(RESTORED, observed=NEW)):
            self.assertEqual(finish(offer().trial, SESSION, SMALL, MENU, None, rollback),
                             Result("paused", OLD.key, None))

    def test_stale_project_or_withdrawn_candidate(self):
        withdrawn = discover(RULES, (OLD,), OLD.key)
        self.assertEqual(finish(offer().trial, SESSION, SMALL, withdrawn, PROBE, RESTORED),
                         Result("restored", OLD.key, OLD.key))
        for new in (replace(SESSION, revision=5), replace(SESSION, project="other"),
                    replace(SESSION, saved=OTHER.key)):
            self.assertEqual(finish(offer().trial, new, SMALL, MENU, PROBE, RESTORED),
                             Result("refresh", new.saved, None))
        self.assertEqual(finish(offer().trial, SESSION, LARGE, MENU, PROBE),
                         Result("refresh", OLD.key, None))


if __name__ == "__main__":
    if sys.argv[1:] == ["--example"]:
        print("Synthetic alternatives. No device or performance measurements.")
        for situation, answer in walkthrough():
            print(f"{situation:32} {answer}")
    else:
        unittest.main()
