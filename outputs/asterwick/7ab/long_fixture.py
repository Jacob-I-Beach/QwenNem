"""Reconstruct the amended long-input condition with the original deterministic rows."""
def bank(n=12000):
    import random
    rng=random.Random(4939186)
    return [f"record {i:04d}  bay {rng.choice('ABCDEF')}{rng.randrange(100)}  vendor {rng.choice(['satin','brass','birch','reed','canvas','cotton','copper','zinc'])}  cartons {rng.randrange(11,190)}  returns {rng.randrange(8)}  closed" for i in range(n)]

def make(rows,size,edit=False):
    rows=rows[:size]
    rows[7]='Wren invoice R17 shipped 73 cartons before returns.'
    rows[size//2]='Wren R17 approved return 9 cartons. Retire the draft that used 18.'
    rows[-47]='Wren R17 destination ORCHID. An unsigned later draft suggests LIME.'
    rows[-6]='Signed correction for Wren R17. Approved return is 11 cartons, replacing 9.' if edit else 'The order revision desk has closed.'
    prompt=('Read this dispatch ledger. Use signed corrections over drafts.\n'+'\n'.join(rows)+'\nGive only the current Wren R17 destination, net cartons and the deposit if recorded, otherwise UNKNOWN, as comma-separated fields.')
    return dict(model='inkling2-mini-local',messages=[dict(role='user',content=prompt)],temperature=0,max_tokens=1536,reasoning_effort='medium',stream=False,seed=85)
