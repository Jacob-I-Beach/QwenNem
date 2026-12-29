"""Two invented desktop tasks, plus live engine stress cases. No I/O or execution."""
import random


def task(family, edited=False):
    assert family in ('silk', 'atlas')
    rng = random.Random(1291 if family == 'silk' else 8812)
    # Inert tool declarations exercise the installed Studio system-prefix path.
    tools = [dict(type='function', function=dict(name=f'catalog_{k}',
             description='A disabled example lookup for the offline register.',
             parameters=dict(type='object', properties={'record': {'type':'string'}}))) for k in range(12)]
    # Use a different exact prefix for the two projects.
    guide = '\n'.join(f'{family} reference {i:03}: shelf {rng.randint(0,915):03}, no action required.'
                       for i in range(296))
    system = ('Read the supplied records. Do not use tools. A signed change wins over an unsigned draft. '
              'Use just the requested code. Directory follows.\n' + guide)
    n = 294 if family == 'silk' else 555
    if family == 'silk':
        rows = [f'Lot {i:03}: tray {rng.randint(11,99)}. Finish {rng.choice(["dark","light","matte","gloss"])}. Stored.' for i in range(n)]
        rows[4] = 'For the Marlow order, original tray is RAVEN.'
        rows[n//2] = 'Marlow signed amendment. Current tray is ' + ('LARK.' if edited else 'IBIS.')
        rows[-5] = 'Marlow dispatch lane is WHEAT. Unsigned tray draft says RAVEN.'
        question = 'What dispatch lane is on the Marlow order? Return its code only.'
        follow = 'Which tray now controls the Marlow order? Return just the current code.'
        expected = ('WHEAT', 'LARK' if edited else 'IBIS')
    else:
        rows = [f'Frame {i:03} / strip {rng.randrange(10,99)} / filter {rng.choice(["red","blue","yellow"])} / archived.'
                for i in range(n)]
        rows[11] = 'Tracking record Bell. First calibration filter CEDAR.'
        rows[n//3] = 'Bell signed recalibration replaces CEDAR with ' + ('DUNE.' if edited else 'DAWN.')
        rows[-9] = 'Bell camera is FROST. A provisional unsigned suggestion says use CEDAR.'
        question = 'Give the Bell camera code alone.'
        follow = 'From the same records, give only the controlling filter code for Bell.'
        expected = ('FROST', 'DUNE' if edited else 'DAWN')
    user = '\n'.join(rows+[question])
    return [dict(role='system',content=system),dict(role='user',content=user)], tools, follow, expected


def envelope(alias, messages, tools):
    return dict(model=alias,messages=messages,tools=tools,temperature=0,seed=217,
                max_tokens=96,reasoning_effort='none',stream=False)


def start(family,alias):
    messages, tools, _, _ = task(family)
    return envelope(alias,messages,tools)


def helper(family,alias,seq=0):
    # A separate, unrelated model call. Never grants permission or invokes any tool.
    label = ('OLIVE' if family=='silk' else 'PEAR') if not seq else 'SABLE'
    data = '\n'.join(f'Background entry {i+seq*300}: unmarked. Group {family}.' for i in range(109))
    return envelope(alias, [dict(role='user',content=data+'\nReview tag '+label+'. Reply with only this tag.')], []), label


def followup(family,alias,answer,edited=False):
    messages, tools, question, expected = task(family,edited)
    return envelope(alias,messages+[dict(role='assistant',content=answer),
                                    dict(role='user',content=question)],tools), expected[1]
