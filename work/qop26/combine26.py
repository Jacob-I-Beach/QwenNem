"""Predeclare a transfer check of observed interactions. Keep the initial N/R2 scope contrast."""
from base26 import *
import scope26 as prog
def plan():
    print(freeze(OUT/'combination-plan.json',dict(prior=sha(OUT/'scope-plan.json'),driver=sha(H/'combine26.py'),
        extra=['F','RF','R'],design='Test the shared expert and recurrence interaction highlighted on the known build request across the same six new authority pairs as scope. Extra subsets added before inspecting scope outcomes. Run the F, RF and R subsets. Use the existing N and full R2 attempts as references. No promotions or edits. Calculate the difference of differences RF minus F minus R plus N for appropriate initial choices and final answers. Distinguish a general preference for public lookups from success in choosing the right source for both members of a pair.')))
def run():
    plan()
    with prog.t.engine.st.reserve('scope-extra')as root:
        for t in ['F','RF','R']:
            prog.t.one(root,t,prog.corpus(),'scope')
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:plan()
