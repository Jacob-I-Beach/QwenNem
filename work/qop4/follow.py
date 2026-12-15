"""Run only the prescribed long-budget controls and the separately frozen exploratory grammar pass."""
from analyze import *
import contracts
if __name__=='__main__':
    origin=export()
    assert len(origin)==102
    passes=spot(origin)
    extra=longer(origin,passes)
    print('Triggered paired longer control:',extra,flush=True)
    save(OUT/'long-trigger.json',dict(chosen=extra,selector='Fresh first-attempt miss within 8 re-encoded tokens of the thinking cutoff on either width. First two qualifying cases in the prespecified split order. No grade replacements.'))
    if extra:
        trial.start('wave1','long',extra)
        export(extra)
    print('Starting secondary grammar study after verifying the primary trial',flush=True)
    contracts.run()
