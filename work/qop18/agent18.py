"""Independent Desktop work after the numerical diagnostic."""
from paths18 import *
import desktop18 as desktop,projects18 as tasks,run18
TITLES=dict(zip(tasks.cases(),['Song throughput','Dock handoff','Registration deadline','Pickup register','One-pass code repair','Personal choice','Revised measurement','Witness attribution']))
ROSTER={'A':'adaptive','R':'reset','N':'numbers','S':'story','P':'protected','V':'wide','B':'both','H':'high','L':'low','W':'warm'}
NAMES={'A':'Adaptive','R':'Project reset','N':'Fixed numerical','S':'Fixed narrative','P':'Protect and reset','V':'Aligned rounding','B':'Rounding and reset','H':'Protect high','L':'Protect low','W':'Warm adaptive'}
def choose():
    table=read(OUT/'work-results.json')['summary']
    root=table['reset']
    better=[i for i,k in ROSTER.items()if i not in ['A','R']and table[k]['stable']>root['stable']and table[k]['seconds']<=root['seconds']*1.10]
    better.sort(key=lambda i:(-table[ROSTER[i]]['stable'],table[ROSTER[i]]['seconds']))
    return ['A','R']+better[:1]
def plan():
    chosen=choose()
    seq=[(ROSTER[k],['62','67','61','63','64','65','66','68'],k)for k in chosen]
    freeze(OUT/'desktop-plan.json',dict(order=seq,titles=TITLES,projects=tasks.cases(),outcomes=tasks.rubrics(),tests=tasks.hidden(),
       drivers={k:sha(H/(k+'18.py'))for k in ('desktop','agent','audit','projects','run')},eligibility=sha(OUT/'work-results.json'),
       design='Use isolated profiles of the bundled Qwen Code Desktop agent against the same original files and a locked synthetic source catalog. Primary comparison is cold-profile adaptation versus numerical preload plus per-project reset. This compares full policies. More than one thing differs between them. Same requested project sequence for each, isolated workspace contents, no chat prefix across projects. Reuse history within a project including the second user turn. No external teacher or user approvals. The optional third arm requires strictly more successes repeated in both orders and within 110% of reset seconds in the earlier test. Break ties by time.',
       timing='Ninety seconds per user turn. Extra High, temperature zero, same 896 thinking and 1536 output caps per foreground call as the prior agent study. Record tool actions, changed files, false claims, questions and handoff. End on a question about the undisclosed preference. Count each project once per policy. Track exact initial request hashes and token counts. Use the existing offline no-network WASI checker for hidden code tests.',
       limits='Primary grade requires the requested outcome and its support in scope on time. Report machine scores before any semantic review. Retain deadlines, omissions, unsupported claims and alternative valid wording. The eight synthetic projects are a scale-up from single replies to agent delivery. No general ability, deployment or per-domain parity claim.'))
    return seq
if __name__=='__main__':
    seq=plan()
    print(seq,flush=True)
    if '--live'in sys.argv:desktop.run(seq)
