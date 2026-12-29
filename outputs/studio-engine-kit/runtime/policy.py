"""Design-only admission policy. No network, model calls, or execution authority.

All timings are milliseconds, bytes are integers. Host estimates must refer to
the CURRENT device and the native baseline, with the same prompt and workload.
The GPU experiment measures an explicit opportunity, not this selector.
"""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Opportunity:
    profile: str
    version_bound: bool
    owner_bound: bool
    scope_live: bool
    exact_export: bool
    has_media: bool
    speculative: bool
    foreground_tokens: int
    payload_bytes: int
    host_room_after_reserve: int
    device_room_after_reserve: int
    required_device_bytes: int
    native_remaining_read_ms: float
    restored_remaining_read_ms: float
    copy_ms: float
    restore_ms: float
    eviction_cost_ms: float
    return_chance: float


@dataclass(frozen=True)
class Decision:
    path: str
    why: str
    net_ms: float = 0


def decide(x: Opportunity) -> Decision:
    """Fail closed on unidentified tasks. The review itself must still run."""
    if not (x.owner_bound and x.scope_live and x.version_bound):
        return Decision("clear", "identity, lifecycle or generation missing")
    if x.profile == "qwen-native":
        return Decision("native", "measure existing parking first")
    if x.profile != "inkling-64-text" or not x.exact_export or x.has_media or x.speculative:
        return Decision("recompute", "no compatible export contract")
    metrics = (x.native_remaining_read_ms, x.restored_remaining_read_ms,
               x.copy_ms, x.restore_ms, x.eviction_cost_ms, x.return_chance)
    if any(not isfinite(v) or v < 0 for v in metrics) or x.return_chance > 1:
        return Decision("native", "untrusted cost estimate")
    if not 4096 <= x.foreground_tokens <= 24576:
        return Decision("native", "unqualified size")
    if not 0 < x.payload_bytes <= min(640 << 20, x.host_room_after_reserve):
        return Decision("native", "insufficient host room")
    if not 0 <= x.required_device_bytes <= x.device_room_after_reserve:
        return Decision("native", "insufficient device room")
    net = x.return_chance * (
        x.native_remaining_read_ms - x.restored_remaining_read_ms - x.restore_ms
    ) - x.copy_ms - x.eviction_cost_ms
    if not isfinite(net) or net <= 0:
        return Decision("native", "native recovery is preferable")
    return Decision("consider", "reserve only after independent adapter confirmation",net)


def test():
    from dataclasses import replace
    # Arbitrary unit examples exercise policy boundaries. No timing predictions.
    x = Opportunity("inkling-64-text",True,True,True,True,False,False,8192,
                    180<<20,200<<20,64<<20,32<<20,500,100,40,10,3,0.5)
    cases = [
        ({}, "consider"), ({"profile":"qwen-native"}, "native"),
        ({"owner_bound":False}, "clear"), ({"version_bound":False}, "clear"),
        ({"scope_live":False}, "clear"), ({"profile":"unknown"}, "recompute"),
        ({"has_media":True}, "recompute"), ({"speculative":True}, "recompute"),
        ({"exact_export":False}, "recompute"), ({"foreground_tokens":24577}, "native"),
        ({"foreground_tokens":4095}, "native"), ({"return_chance":0}, "native"),
        ({"eviction_cost_ms":500}, "native"), ({"return_chance":float("nan")}, "native"),
        ({"host_room_after_reserve":400}, "native"), ({"required_device_bytes":65<<20}, "native"),
        ({"payload_bytes":0}, "native"), ({"return_chance":1.01}, "native"),
        ({"required_device_bytes":-1}, "native"), ({"copy_ms":float("inf")}, "native"),
    ]
    for change, expected in cases:
        assert decide(replace(x,**change)).path == expected, change
    assert decide(x).net_ms == 152.0
    return len(cases)


if __name__ == "__main__":
    print(test(), "synthetic policy checks passed")
