"""Postprocess the measured replay folder separately from the primary sessions."""
from base24 import *
import run24,forkresult24
def main():
    p=read(OUT/'forks/design-v2.json')
    previous=run24.R
    try:
        run24.R=H/'fork-run'
        result=run24.reconcile(W/'counterfactual2/fixed',['99N']+p['order'])
    finally:run24.R=previous
    save(OUT/'forks/data.json',result)
    forkresult24.run()
if __name__=='__main__':main()
