"""Exposed questions and host-normalized receipts. Only the two Pew rows are public facts."""
from dataclasses import dataclass, replace

from evidence import Claim, Graph, Question, Source, Window, parse

OWNER = "study"
DATE = "2026-09-01"
PUBLISHER = "Pew Research Center"
FEB = "https://www.pewresearch.org/wp-content/uploads/sites/8/2016/02/PJ_2016.02.25_Reddit_FINAL.pdf#page=4"
MAY = ("https://www.pewresearch.org/journalism/wp-content/uploads/sites/8/2016/05/"
       "PJ_2016.05.26_Reddit_Final_Update.pdf#page=4")
USE = Claim("Reddit", "Jan-Feb 2016", "uses site", "share", "US adults", "%")
NEWS = replace(USE, metric="gets news on site", base="US adult Reddit users")


def row(claim, value):
    c = claim
    return f"{c.period}|{c.column}|{c.base}|{c.unit}\n{c.entity}|{c.metric}|{value}\n"


def table(key, publisher, pairs, *, url=None, origin=None, issued=DATE, places=(), **meta):
    """Fixture builder. The reader is given explicit offsets, never a resolver or search API."""
    text, locators = "", []
    for i, (claim, value) in enumerate(pairs):
        text += row(claim, value)
        locators.append((len(text), places[i] if places else f"Table 1, row {i+1}"))
    return Source(key, url or f"https://tables.example/{key}", publisher, origin or key, issued,
                  state="read", rows=tuple(locators), windows=(Window(0, text),), **meta)


def slice_read(source, *ranges):
    """Drop the omitted bytes before calling the policy."""
    whole = source.windows[0].text
    return replace(source, windows=tuple(Window(a, whole[a:b]) for a, b in ranges))


def survey():
    locations = ("PDF page 4, use chart", "PDF page 4, news bar")
    old = table("feb", PUBLISHER, [(USE, "7"), (NEWS, "78")], url=FEB,
                origin="ATP-2016-Jan", issued="2016-02-25", places=locations)
    revised = table("may", PUBLISHER, [(USE, "4"), (NEWS, "70")], url=MAY,
                    origin=old.origin, issued="2016-05-26", places=locations, replaces=(old.key,))
    return old, revised


def survey_grid():
    old, revised = survey()
    for claim, before, after in ((USE, "7", "4"), (NEWS, "78", "70")):
        for day, truth in (("2016-04-30", before), ("2016-05-26", after)):
            q = Question(claim, day, (PUBLISHER,))
            for order in ((old, revised), (revised, old)):
                yield q, Graph(OWNER, order), truth


def first_primary(q, graph):
    """Deliberately weak control. Ignores issue date, replacement, base, column and unit."""
    for s in graph.sources:
        if s.role == "primary" and s.publisher in q.publishers:
            for _, text in s.passages(graph.owner):
                c, value = parse(text)
                if (c.entity, c.metric) == (q.claim.entity, q.claim.metric):
                    return value
    return None


@dataclass(frozen=True)
class Case:
    pair: str
    setting: str
    question: Question
    graph: Graph
    state: str
    action: str
    value: str | None = None
    target: str | None = None
    reads: int = 1


def paired():
    """Two nearby decisions per pair. The published grid is evaluated separately."""
    def graph(*sources, search="exhausted"):
        return Graph(OWNER, sources, search)

    q = Question(Claim("Loom", "2025", "recycled fiber", "share", "all fabric", "%"),
                 DATE, ("Mill",))
    c = q.claim
    t = table("fiber", "Mill", [(c, "12")], focus=c)
    n = t.rows[0][0]
    hidden = slice_read(t, (0, 4), (5, n))
    yield Case("textiles", "full header", q, graph(t), "supported", "answer", "12")
    yield Case("textiles", "one missing character", q, graph(hidden), "pending",
               "read_range", target=t.key)
    yield Case("population", "all fabric", q, graph(t), "supported", "answer", "12")
    yield Case("population", "different base", replace(q, claim=replace(c, base="exports")),
               graph(t), "limited", "report_limits")

    c = Claim("Wren Basin", "June", "rainfall", "mean", "observed days", "mm")
    q = Question(c, DATE, ("Basin Lab",))
    t = table("gauge", "Basin Lab", [(c, "14.5"), (replace(c, column="max"), "51")])
    yield Case("weather", "mean", q, graph(t), "supported", "answer", "14.5")
    yield Case("weather", "maximum", replace(q, claim=replace(c, column="max")),
               graph(t), "supported", "answer", "51")
    yield Case("scale", "millimetres", q, graph(t), "supported", "answer", "14.5")
    yield Case("scale", "inches", replace(q, claim=replace(c, unit="inches")),
               graph(t), "limited", "report_limits")

    c = Claim("Fathom", "S2", "closing credits", "runtime", "episode 4", "seconds")
    q = Question(c, DATE, ("Archive", "Studio"))
    a = table("archive", "Archive", [(c, "18")])
    b = table("studio", "Studio", [(c, "18.00")])
    m = table("mirror", "Studio", [(c, "18")], origin=a.origin, role="copy")
    check = replace(q, minimum=2)
    yield Case("film", "independent", check, graph(a, b), "supported", "answer", "18")
    yield Case("film", "reprint", check, graph(a, m), "limited", "report_limits")
    lead = Source("studio", b.url, b.publisher, b.origin, DATE, focus=c)
    yield Case("request", "sufficient", q, graph(a, lead), "supported", "answer", "18")
    yield Case("request", "explicit second check", check, graph(a, lead),
               "pending", "open", target=lead.key)
    disputed = replace(lead, challenge=True)
    yield Case("dispute", "warning visible", q, graph(a, disputed), "pending", "open",
               target=lead.key)
    yield Case("dispute", "budget spent", q, graph(a, disputed), "limited", "report_limits",
               reads=0)
    other = table("studio", "Studio", [(c, "25")])
    yield Case("follow-up", "convergent", q, graph(a, b), "supported", "answer", "18")
    yield Case("follow-up", "contradictory", q, graph(a, other), "conflict", "report_conflict")

    c = Claim("Kestrel East", "2026", "carriages", "standard", "per train", "cars")
    q = Question(c, DATE, ("Rail Works",))
    t = table("train", "Rail Works", [(c, "4")])
    yield Case("rail", "line known", q, graph(t), "supported", "answer", "4")
    ambiguous = replace(q, claim=replace(c, entity="Kestrel"), choices=("Kestrel East", "Kestrel Bay"))
    yield Case("rail", "two lines", ambiguous, graph(t), "ambiguous", "ask")
    yield Case("authority", "operator", q, graph(t), "supported", "answer", "4")
    yield Case("authority", "club", q, graph(replace(t, publisher="Rail Club")),
               "limited", "report_limits")
    yield Case("discovery", "no lead yet", q, graph(search="new"), "pending", "discover")
    yield Case("discovery", "no results", q, graph(search="empty"), "limited", "report_limits")

    c = Claim("Jade", "Autumn", "listed", "accepted works", "round one", "boolean")
    q = Question(c, DATE, ("Gallery",), register=("east", "west"))
    east = table("east", "Gallery", [(replace(c, entity="Elm"), "yes")], complete_list=True)
    west = table("west", "Gallery", [(replace(c, entity="Tide"), "yes")], complete_list=True)
    yield Case("gallery", "complete rosters", q, graph(east, west),
               "absent_from_register", "answer", "no")
    yield Case("gallery", "unknown extraction", q, graph(east, replace(west, complete_list=False)),
               "limited", "report_limits")
    q = replace(q, register=())
    t = table("status", "Gallery", [(c, "no")])
    yield Case("negative", "direct negative", q, graph(t), "supported", "answer", "no")
    yield Case("negative", "no matching record", q, graph(east, west), "limited", "report_limits")
