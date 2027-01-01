"""Exposed Inkling control. Repeat the first four case IDs under both conditions with a wider budget."""
import portability
def sequence():
    seen=[t['id']for t,_ in list(portability.sequence())[:4]]
    for t,tag in portability.sequence():
        if t['id'] in seen:yield t,tag
def prompt(t,arm,model):
    return dict(portability.prompt(t,arm,model),max_tokens=768)
