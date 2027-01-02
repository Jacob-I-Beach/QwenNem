"""Pure decisions on synthetic observations. No loading, file inspection or permissions.

A host would authenticate the catalog, measure identities independently, supply
fresh versions and consume each attempt once. This example cannot do any of that.
"""
from dataclasses import dataclass
from typing import NamedTuple


class Pin(NamedTuple):
    size: int
    sha256: str


@dataclass(frozen=True)
class Profile:
    key: str                 # stable variant ID, never a filename
    source: str              # publisher, family, immutable revision
    quant: str
    weights: tuple[Pin, ...]
    projector: Pin | None
    tokenizer: str
    template: str
    worker: str              # build identity including runtime libraries
    context: int
    tools: str               # exact adapter/schema at the tested setting


@dataclass(frozen=True)
class Entry:
    expected: Profile
    replaces: str | None = None
    enabled: bool = True     # synthetic catalog policy, no distribution rights


@dataclass(frozen=True)
class Menu:
    offers: tuple[Profile, ...]
    upgrades: tuple[str, ...]
    issues: tuple[tuple[str, str], ...]


def discover(catalog, inventory, saved):
    """A host can call this again after a completed install. Never change selection."""
    offers, upgrades, issues = [], [], []
    for key in sorted({item.key for item in inventory}):
        rules = [r for r in catalog if r.expected.key == key]
        items = [p for p in inventory if p.key == key]
        if not rules:
            issues.append((key, "unrecognized"))
        elif len(items) != 1 or len(rules) != 1:
            issues.append((key, "ambiguous"))
        elif rules[0].enabled is not True:
            issues.append((key, "withheld"))
        elif items[0] != rules[0].expected:
            issues.append((key, "mismatch"))
        else:
            offers.append(rules[0].expected)
            if saved and rules[0].replaces == saved:
                upgrades.append(key)
    return Menu(tuple(offers), tuple(upgrades), tuple(issues))


class Space(NamedTuple):
    """MiB. Free amounts already exclude the host's protected reserves."""
    vram: int
    physical: int
    commit: int
    disk: int


@dataclass(frozen=True)
class Host:
    machine: str             # includes rig, driver and app build
    configuration: str       # includes placement, cache and calibration version


@dataclass(frozen=True)
class Request:
    target: str | None       # explicit user choice
    mode: str                # replace or coexist
    context: int
    vision: bool
    tools: str


@dataclass(frozen=True)
class Session:
    project: str
    revision: int
    saved: str | None
    active: Profile | None   # incumbent recorded when the user opened the switch


@dataclass(frozen=True)
class Trial:
    attempt: str             # host-issued, fresh for each attempt
    prior: Session
    host: Host
    request: Request
    candidate: Profile


@dataclass(frozen=True)
class Envelope:
    """Synthetic incremental peak above the stated baseline for this workload."""
    host: Host
    request: Request
    candidate: Profile
    retained: Profile | None
    peak: Space


@dataclass(frozen=True)
class Snapshot:
    attempt: str
    host: Host
    retained: Profile | None
    free: Space


class Plan(NamedTuple):
    status: str
    trial: Trial | None = None


def plan(menu, attempt, session, host, request, envelope, snapshot):
    """Only report eligibility for a supervised trial. Never predict latency."""
    if not menu.offers:
        return Plan("setup")
    if request.target is None:
        return Plan("choose")
    candidate = next((p for p in menu.offers if p.key == request.target), None)
    if candidate is None:
        return Plan("unavailable")
    if (request.mode not in ("replace", "coexist")
            or type(request.context) is not int or request.context != candidate.context
            or type(request.vision) is not bool or (request.vision and candidate.projector is None)
            or request.tools != candidate.tools):
        return Plan("unsupported")
    retained = session.active if request.mode == "coexist" else None
    if request.mode == "coexist" and (retained not in menu.offers or retained == candidate):
        return Plan("invalid-pair")
    if (not isinstance(envelope, Envelope) or envelope.host != host
            or envelope.request != request or envelope.candidate != candidate
            or envelope.retained != retained):
        return Plan("qualification-needed")
    # Do not add the old worker's estimated footprint back to a free-space reading.
    if (not attempt or not isinstance(snapshot, Snapshot) or snapshot.attempt != attempt
            or snapshot.host != host or snapshot.retained != retained):
        return Plan("remeasure")
    if (not isinstance(envelope.peak, Space) or not isinstance(snapshot.free, Space)
            or any(type(n) is not int or n < 0 for n in envelope.peak + snapshot.free)):
        return Plan("invalid-capacity")
    for resource, need, free in zip(Space._fields, envelope.peak, snapshot.free):
        if need > free:
            return Plan("pressure-" + resource)
    return Plan("trial-only", Trial(attempt, session, host, request, candidate))


@dataclass(frozen=True)
class Readiness:
    attempt: str
    phase: str               # candidate or restore
    observed: Profile
    host: Host
    healthy: bool            # includes workload probe and resource recheck
    retained: Profile | None = None


class Result(NamedTuple):
    status: str
    saved: str | None        # selection for this project
    serving: str | None      # None means unconfirmed


def finish(trial, current, host, menu, probe, restore=None):
    """Recheck policy and session. A fallback requires its own fresh observation."""
    if current != trial.prior or trial.host != host:
        return Result("refresh", current.saved, None)

    def ready(receipt, phase, profile, retained=None):
        return (profile in menu.offers and isinstance(receipt, Readiness)
                and receipt.healthy is True
                and (retained is None or retained in menu.offers)
                and receipt == Readiness(trial.attempt, phase, profile, host, True, retained))

    partner = current.active if trial.request.mode == "coexist" else None
    if ready(probe, "candidate", trial.candidate, partner):
        chosen = trial.candidate.key
        return Result("selected", chosen, chosen)
    if current.active and ready(restore, "restore", current.active):
        return Result("restored", current.saved, current.active.key)
    return Result("paused", current.saved, None)
