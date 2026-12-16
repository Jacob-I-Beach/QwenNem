from base28 import *
def freeze_training():
    design=read(OUT/'design.json')
    assert sha(OUT/'test-inputs.json')==design['subjects']and design['model']==sha(H/'depth28.py')
    return freeze(OUT/'optimization.json',dict(plan=sha(OUT/'design.json'),fit=sha(H/'train28.py'),model=sha(H/'depth28.py'),
      device=sha(H/'device28.py'),points=[8,16,24,32],rank=8,seed=390776,method='Same R3 parent, 128 dialogues, assistant-only segments with verified action syntax, conditional thought handoff labels and answer token loss. Add weighted correct-versus-rival loss on 80 measured divergence points. No loss on prior wrong or redundant tool calls. Two epochs, 8 dialogues per update. Checkpoint selection by lowest weighted loss over the 16 development cases, breaking ties by earlier checkpoint. Equal target tokens and shuffles. Depth and number of trainable coefficients change together.'))
if __name__=='__main__':
    print('Frozen',freeze_training(),flush=True)
    if '--live'in sys.argv:
        from device28 import invoke
        invoke('training','train28.py')
