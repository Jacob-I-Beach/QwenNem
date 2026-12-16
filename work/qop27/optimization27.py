"""Freeze model choice, optimizer settings and the training partition before fitting."""
from base27 import *
from plan27 import plan
from device27 import invoke
if __name__=='__main__':
    print(freeze(OUT/'optimization.json',dict(fit=sha(H/'train27.py'),model=sha(H/'suffix27.py'),parent=plan(),rank=12,seed=38039,checks=[11,22,33,44],
       objectives=['complete','final'],decision='Minimum final-reply loss averaged over 12 development dialogues, then earlier step. Four fixed checkpoints per arm. Never compare or choose on any transfer score.',
       details='44 AdamW updates per run with 8 independent dialogues per update, identical initial factors, identical shuffles. LR left .00076, right .0015. Frobenius cap .018 per projection. BF16 frozen base and FP32 residuals and factors. Cache the frozen output of recurrent block before its first trainable projection. Recompute all affected activations on every pass, including router probabilities, all selected experts, shared experts, causal attention and output. Freeze all weights below block 38.')),flush=True)
    if '--live'in sys.argv:invoke('training','train27.py')
