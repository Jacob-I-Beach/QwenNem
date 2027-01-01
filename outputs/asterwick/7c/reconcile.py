"""A read-only decision reference for resuming one create-if-absent operation.

Use only records resolved by the host. This is not an authority store, a tool
dispatcher or a permission grant. Every effect still needs the live gateway.
"""
from dataclasses import dataclass
from enum import Enum


class Next(str, Enum):
    HOLD = "hold"
    STOP = "stop"
    INSPECT = "inspect"
    CONFIRM = "review"
    CONFLICT = "conflict"
    OBSERVED = "done"
    GATEWAY = "check_live_gateway"


@dataclass(frozen=True)
class Target:
    owner: str
    task: str
    revision: int
    destination: str
    desired: bytes


@dataclass(frozen=True)
class Decision:
    target: Target
    status: str
    expires_at: int | None = None


@dataclass(frozen=True)
class Reading:
    target: Target
    generation: int
    # None means an independently verified absence. No reading means unknown.
    contents: bytes | None


def _valid(t):
    return (isinstance(t, Target) and
            all(type(k) is str and k.strip() for k in (t.owner, t.task, t.destination))
            and type(t.revision) is int and t.revision > 0 and type(t.desired) is bytes)


def recommend(*, target, decision, reading, current_owner, generation, now,
              dispatched, withdrawn=False):
    """An immutable scope and a current writer generation must come from outside the model."""
    if (not _valid(target) or current_owner != target.owner or type(generation) is not int
            or generation < 0 or type(now) is not int or now < 0
            or type(withdrawn) is not bool or type(dispatched) is not bool):
        return Next.HOLD
    if withdrawn:
        return Next.STOP
    if decision is not None:
        if (not isinstance(decision, Decision) or not _valid(decision.target)
                or decision.target.owner != current_owner or decision.target.task != target.task
                or decision.target.revision > target.revision):
            return Next.HOLD
        if decision.status in ("withdrawn", "declined"):
            return Next.STOP
    if (not isinstance(reading, Reading) or not _valid(reading.target)
            or reading.target != target or type(reading.generation) is not int
            or reading.generation != generation):
        return Next.INSPECT
    if reading.contents is not None:
        if type(reading.contents) is not bytes:
            return Next.HOLD
        return Next.OBSERVED if reading.contents == target.desired else Next.CONFLICT
    if dispatched or decision is None or decision.target != target:
        return Next.CONFIRM
    if (decision.status != "approved" or type(decision.expires_at) is not int
            or now >= decision.expires_at):
        return Next.CONFIRM
    # A race is still possible. Recheck scope, grant consumption, exclusive
    # creation and the postcondition inside the actual effect owner.
    return Next.GATEWAY
