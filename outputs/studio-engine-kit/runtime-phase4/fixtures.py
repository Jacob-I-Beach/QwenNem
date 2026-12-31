"""Two invented ledgers and independent review requests for the Inkling trial.

No I/O. The directory and inert declarations make the installed opening cache
eligible. No function is implemented. A real run must append its actual reply.
"""

import random


JOBS = ("tide", "press")


def _directory(job):
    rng = random.Random(176542 if job == "tide" else 192041)
    title = "coastal survey" if job == "tide" else "print workshop"
    regions = ("north", "south", "west", "east")
    guide = [
        f"Index {i:03d}. Section {rng.choice(regions)}. Shelf {rng.randrange(100, 999)}. Reference only."
        for i in range(280)
    ]
    return (
        f"Read the supplied {title} records. Use the latest signed correction when one is supplied. "
        "Answer each question with only the requested uppercase code. "
        "No tools are available. Do not call any function. The following directory lists background references.\n"
        + "\n".join(guide)
    )


def _tide(edited):
    rng = random.Random(718327)
    rows = [
        f"Station {i:04d}. Gauge {rng.randrange(10, 99)}. Basin {rng.choice(('north', 'south', 'west'))}. Tested."
        for i in range(1190)
    ]
    team = "GOLD" if edited else "BLUE"
    rows[42] = f"Rill Point survey. The signed field log assigns crew code {team}."
    rows[len(rows) // 2] = (
        "Rill Point equipment sheet. The primary gauge code is LANTERN. "
        "The reserve gauge code is FERN. The crew will use the primary gauge unless a signed correction arrives."
    )
    rows[-24] = "Rill Point survey. The launch pier has code FINCH."
    questions = (
        "For the Rill Point survey, what is the launch pier code? Give just the code.",
        "What crew code does the signed Rill Point field log assign? Give just the code.",
        "Signed correction from the survey chief. For Rill Point, use the reserve gauge in place of the primary gauge. "
        "The crew and pier stay the same. What gauge code is now in effect? Give just the code.",
    )
    return rows, questions, ("FINCH", team, "FERN")


def _press(edited):
    rng = random.Random(271309)
    rows = [
        f"Proof {i:04d} / sheet {rng.randrange(10, 99)} / stock {rng.choice(('linen', 'cotton', 'silk'))} / filed."
        for i in range(1290)
    ]
    room = "WEST" if edited else "EAST"
    rows[74] = (
        "Orchard poster. The original run uses the matte stock, code BROOK. "
        "The glossy stock is held in reserve under code PEARL."
    )
    rows[len(rows) // 2 + 28] = f"Orchard poster. The signed work order lists the finishing room code as {room}."
    rows[-61] = "Orchard poster. The press operator code is SWIFT."
    questions = (
        "Give only the press operator code for the Orchard poster.",
        "From the signed work order, give only the finishing room code for the Orchard poster.",
        "Signed correction from the workshop director. Switch the Orchard poster from matte to glossy stock. "
        "All other instructions remain in effect. Which stock code now applies? Give just the code.",
    )
    return rows, questions, ("SWIFT", room, "PEARL")


def prompts(job, variant="normal"):
    """Return a fresh mutable main history, three questions and three expected answers."""
    if job not in JOBS or variant not in ("normal", "edited"):
        raise ValueError("Unknown synthetic job or variant")
    rows, questions, expected = (_tide if job == "tide" else _press)(variant == "edited")
    messages = [
        dict(role="system", content=_directory(job)),
        dict(role="user", content="\n".join([*rows, questions[0]])),
    ]
    return messages, questions, expected


def _declarations():
    return [
        dict(type="function", function=dict(
            name=f"reference_index_{i:02d}",
            description="Inactive example of a read-only directory lookup.",
            parameters=dict(type="object", properties={"entry": {"type": "string"}}),
        ))
        for i in range(12)
    ]


def payload(history):
    """Freeze each request so appending the next turn cannot mutate an earlier receipt."""
    messages = [dict(m) for m in history]
    tools = _declarations() if messages and messages[0]["role"] == "system" else []
    return dict(model="inkling2-mini-local", messages=messages, tools=tools, temperature=0,
                seed=845, max_tokens=1536, reasoning_effort="none", stream=False)


def review(index):
    if type(index) is not int or index not in (0, 1):
        raise ValueError("Unknown synthetic review")
    tag = ("FLINT", "ROSE")[index]
    rows = [f"Audit card {i + 200 * index:03d}. Review complete." for i in range(112)]
    rows.append(f"The review tag is {tag}. Respond with the uppercase tag only.")
    return payload([dict(role="user", content="\n".join(rows))]), tag
