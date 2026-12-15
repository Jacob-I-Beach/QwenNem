"""Preregistered follow-up on the previously unswept adjacent blocks. No retuning."""
from paths17 import *
import cases17 as cases
DEPTH=[23,24,28,29,30,31,32,33,34,35,36,37,38,39]
CENTERS=[30,31,32,33,34,35,36,37,38,39]
def plan():
    return freeze(OUT/'late-plan.json',dict(code=sha(H/'late17.py'),builder=sha(H/'latebuild17.py'),previous=sha(OUT/'prior-activation.json'),cases=digest(enc(cases.new())),studied=CENTERS,
        trigger='On 32 older quantity prompts the full interchange at 32 changed the mean correct-over-foil margin by 0.80, at 36 by 4.52. Block 35 is an attention layer. This follow-up was designed after inspecting those cases. The 48 new prompts from the main protocol were generated already. Their outcomes have not been used to select the fine-grained sweep.',
        prediction='For quantities, the increase at 35 relative to 34 will exceed the one-block increases at 33, 34 and 36. Report all successive signed-margin differences and separate decisions. The causal intervention is at the last prompt token only. Distinguish the donor contribution as a whole from the immediate mixer output and from the combined FFN contribution. Swap a previous donor state with its own next mixer as a consistency check against a full next-state swap, then hold the recipient mixer constant. Also combine state 24 with either mixer at 35. Do not treat activation changes as an accuracy fix. No timing inference from this build.'))
if __name__=='__main__':print(plan())
