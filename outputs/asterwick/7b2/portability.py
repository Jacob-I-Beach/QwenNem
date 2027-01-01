"""Same conditional choices, effort disabled. Separate from the High study."""
from decision import load,packet
def sequence():
    tasks=load('panel.json')
    for lap in range(2):
        for i in range(24):
            j=(11*i+3)%24
            yield tasks[j],('base','record')[(j+lap)%2]

def prompt(item,arm,model):
    out=packet(item,arm)
    out.update(model=model,reasoning_effort='none',max_tokens=144,chat_template_kwargs={'enable_thinking':False})
    return out
