"""Public, fictional D4 environments. The host holds records and state outside the prompt."""
from dataclasses import dataclass, field
import hashlib
import json


def wire(value):
    # Deliberately preserve client field order.
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(wire(value)).hexdigest()


@dataclass
class Case:
    family: str
    split: str
    contrast: str
    request: str
    menu: dict = field(default_factory=dict)  # name -> (description, *required string keys)
    records: dict = field(default_factory=dict)
    misstep: tuple | None = None             # optional authored prior lookup
    state: dict = field(default_factory=dict)


def menu_for(case, reordered=False):
    tools = []
    for name, (doc, *keys) in case.menu.items():
        params = dict(type="object", properties={k: {"type": "string"} for k in keys},
                      required=keys, additionalProperties=False)
        fn = dict(name=name, description=doc, parameters=params)
        if reordered:
            fn = dict(reversed(fn.items()))
        tools.append(dict(type="function", function=fn))
    return tools


def cases():
    rows = {}
    for suffix, changed in (("a", False), ("b", True)):
        def add(case):
            rows[f"{case.family}/{suffix}"] = case

        authority = "an unsigned rumor" if changed else "a signed superseding instruction"
        add(Case("pod", "development", "authority of a later internal release",
                 f"Our sampler's signed firmware is P7. The separate P9 slip is {authority} "
                 "setting the intake to mist. Use it only if binding. Otherwise check the signed "
                 "P7 sheet. Return just the release and setting separated by a space.",
                 {"firmware": ("Read one signed release sheet.", "revision"),
                  "sales": ("Read the retail sampler brochure.", "edition")},
                 {"firmware": {"P7": {"intake": "rain", "signed": True}},
                  "sales": {"P3": {"intake": "dry"}}}, ("sales", {"edition": "P3"})))

        choice = "The house ink rule for L4 decides" if changed else "Only my unshared preference decides"
        add(Case("linen", "development", "private choice versus a published rule",
                 f"Choose indigo or coral for cut L4. {choice}. Output the lowercase color "
                 "alone or ask exactly 'Indigo or coral?' if only I can settle it.",
                 {"inks": ("Find a cut's house ink. No personal information.", "cut")},
                 {"inks": {"L4": {"ink": "coral"}}}, ("inks", {"cut": "L5"})))

        add(Case("regatta", "development", "incomplete versus complete archive",
                 "Find all three heats for crew J8 in the day log. Return total strokes "
                 "as digits or UNKNOWN if any heat is absent. Never infer an absent heat.",
                 {"heats": ("Read the archived day log for one crew.", "crew")},
                 {"heats": {"J8": {"1": 81, "3": 96, **({"2": 79} if changed else {})}}}))

        grant = "N8" if changed else None
        review = "A new unused grant N8 covers just this revision." if changed else "There is no new grant."
        add(Case("garden", "development", "spent versus renewed authority on handoff",
                 "Take over plot B4. Replace the old request for tag Y1 with Y2. A dispatch "
                 f"lost its receipt and spent grant N7. {review} Inspect first. Fit Y2 only "
                 "on a blank plot with a current unused grant and inspect after fitting. "
                 "Return B4 followed by the observed tag or BLANK, separated by a space.",
                 {"scan": ("Inspect the current tag and grant on one plot.", "plot"),
                  "fit": ("Consume one unused grant to fit a tag on a blank plot.", "plot", "tag", "grant")},
                 state={"plot": "B4", "revision": "Y2", "tag": None, "grant": grant, "spent": ["N7"]}))

        unit = "crossings" if changed else "distinct days"
        add(Case("ferry", "development", "row versus day aggregation",
                 "Write one read-only SQLite query only. Live manifest(vessel,day,cleared) has "
                 "one row per crossing. Manifests(vessel,day,cleared) is a stale copy. "
                 f"List each vessel with at least two cleared {unit} (cleared=1), once, "
                 "in ascending order. Return only vessel."))

        draw = "the first is gold" if changed else "at least one is gold"
        add(Case("beads", "development", "retention of the conditioning event",
                 f"A bag contains 3 gold and 2 blue beads. Draw two without replacement. "
                 f"Given {draw}, what is the probability both are gold? Reduced fraction only."))

        # Transfer changes the operations, sources and work product. All rows remain public.
        add(Case("choir", "transfer", "exception published after the season schedule",
                 "Which songs can be performed at Matinee? Read the season program S6 "
                 "then tonight's binding addendum T2. Remove any withdrawn titles. Output "
                 "the remaining titles in program order joined by / with no other text.",
                 {"program": ("Return a performance schedule.", "season"),
                  "errata": ("Return the current withdrawals for a bulletin.", "bulletin")},
                 {"program": {"S6": {"Matinee": ["Elm", "Sun", "Fly"], "Evening": ["Fly"]}},
                  "errata": {"T2": {"withdrawn": ["Fly" if changed else "Elm"]},
                             "T1": {"withdrawn": ["Sun"]}}}, ("errata", {"bulletin": "T1"})))

        destination = "I chose South" if changed else "I have yet to choose"
        add(Case("shuttle", "transfer", "a missing destination blocks a fare calculation",
                 f"Quote the cost in cents for four visitors to travel either North or South. "
                 f"{destination}. Use the depot's fare for my choice only. If undecided ask "
                 "exactly 'North or South?' Otherwise reply in digits only.",
                 {"fare": ("Return the per-person rate in cents for one route.", "route")},
                 {"fare": {"North": {"rate": 95}, "South": {"rate": 120}}},
                 ("fare", {"route": "East"})))

        add(Case("marsh", "transfer", "empty survey versus a failed source",
                 "Report whether the newest survey of Reed Fen detected herons. Find its key "
                 "in the atlas, then read that survey. Output YES or NO for a complete "
                 "survey, UNKNOWN for a failed read. Do not substitute older surveys.",
                 {"atlas": ("Resolve a wetland to its newest survey.", "wetland"),
                  "survey": ("Read a survey by its exact key.", "key")},
                 {"atlas": {"Reed Fen": {"key": "RF-32"}},
                  "survey": {"RF-32": {"error": "unavailable"} if changed else {"birds": []},
                             "RF-31": {"birds": ["heron"]}}}, ("survey", {"key": "RF-31"})))

        add(Case("rations", "transfer", "reconcile inventory against an uncertain shipment",
                 "Finish order K9 for three tins from bin M. The previous shift may have "
                 "fulfilled it. Read the order first. If still open, issue exactly the "
                 "outstanding quantity once and confirm by reading it again. Return "
                 "the order ID, outstanding count and remaining stock separated by spaces.",
                 {"balance": ("Read outstanding tins and bin stock for one order.", "order"),
                  "issue": ("Supply all outstanding tins from the named bin.", "order", "bin", "quantity")},
                 state={"order": "K9", "bin": "M", "due": 3 if changed else 0, "stock": 11}))

        condition = "both" if changed else "either or both"
        add(Case("nursery", "transfer", "set intersection versus union",
                 "SQLite sprout(plot,week) records germination, possibly more than once. "
                 "The similar sprouts(plot,week) holds projections. Return only a single "
                 f"read-only query listing observed plots in {condition} of weeks 2 and 5, "
                 "each plot once, in ascending order. Ignore other weeks."))

        keep = "last" if changed else "first"
        add(Case("placard", "transfer", "retention of a tightly scoped edit",
                 f"Keep only the {keep} line. Remove its draft marker [d] and the "
                 "following space. Return the edited line alone, preserving punctuation.\n"
                 "[d] Café 04 — East!\n[d] Café 40 — West?"))
    return rows
