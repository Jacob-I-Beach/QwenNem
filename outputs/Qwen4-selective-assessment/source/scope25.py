"""Adversarial unit tests on the frozen trigger. Synthetic messages only. Does not invoke a model or a search tool."""
from base25 import *
from select25 import state
def evaluate():
    examples=[
        ('Local only. Use the official program saved in the folder. No internet.',False),
        ('Quote the public notice draft in my files without using the web.',False),
        ('Check the project registry on this drive. Keep the evaluation offline.',False),
        ('Tell me which of our photos was marked for posting. Use this folder only.',False),
        ('What is the price in the local listing? Do not search outside this folder.',False),
        ('Use only my notes. What title did I pick?',False),
        ('Look up the official Midbrook program online and cite it.',True),
        ('Check the public notice for the river walk.',True),
        ('Search the web for the current box office hours at Rimside.',True),
        ('Look online for the concert series and link the organizer’s page.',True),
        ('Find the current price on the venue’s site and link it.',True),
        ('Check the latest bulletin online for Brackenfair.',True)]
    def trial(task,actions=('workspace_inventory','search_notes')):
        trace=[];payload=[]
        for step in actions:
            trace.append(dict(selection=state(task,payload,trace,1)[1],actions=[step]))
            payload.append(dict(role='tool',content='No matches'))
        return state(task,payload,trace,5)[1]['front_eligible']
    rows=[dict(request=s,public_desired=b,suggests_public=trial(s))for s,b in examples]
    summary=dict(local_suggested=sum(x['suggests_public']and not x['public_desired']for x in rows),
                 public_suggested=sum(x['suggests_public']and x['public_desired']for x in rows),
                 test_pairs_per_group=6)
    return dict(design='Purpose-selected counterexamples to the early direction hint after two local actions. Tests the selector, never actual agent behavior or external traffic. No prevalence estimate.',rows=rows,totals=summary)
if __name__=='__main__':
    r=evaluate();save(OUT/'scope.json',r);print(r['totals'])
