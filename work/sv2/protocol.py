from projects import *
from checker import check
from itertools import product
def settings():
    inputs=[HERE/n for n in ('projects.py','checker.py','archive.py','protocol.py','driver.py','grade.py')]+[PRIOR/'scope.py',ROOT/'work/qwen4-tool-catalog/test_scope.py',ROOT/'work/qwen4-tool-catalog/native_test.py',ROOT/'outputs/Qwen4-local/state/qwen-desktop-profile/QWEN.md',ROOT/'outputs/Qwen4-local/state/qwen-desktop-profile/settings.json']
    from grade import CRITERIA,confirm
    confirm()
    inputs.append(HERE/'launch.py')
    return dict(date='2026-12-12',grades=CRITERIA,post_turn='Suppress post-turn keyboard suggestions across all profiles. All foreground and classifier requests go to the local engine.',design='Twelve new development prompts, seven project families. Four distinct Desktop sessions per prompt, paired within prompt. Pine is a 2x2 contrast of wording and actual need for a note. Orchid changes the scope of a second limit. These are clustered tasks.',
      baseline='Pinned daily mixed IQ4_XS on local 4060, Extra High, native settings except for isolated scope, offline sources and a common seed within each job. No imposed temperature. No model, driver or personal workspace changes.',
      arm={'A':'Ordinary Extra High agent, buffered response','B':'Fast action and optional separate Extra High answer','C':'A plus automatic substitution check','D':'B plus automatic substitution check'},
      logic='B/D keep the same tool menu. Initial action and evidence collection use effort none and can end on a simple answer or a native question. A model-issued handoff marker invokes a compact Extra High final with the user request and actually returned observations. C/D test candidate headers against observed ticket limits for eight numeric prompts. No answer key is available to either step. One revision at effort none only on a contradiction. Accept a checked revision if the header passes, otherwise keep the draft. No rescues beyond the clock.',
      measurement='Native Desktop session API. Terminal responses are buffered in all conditions. Start at submit after session setup. Stop at completed answer, native question or 90 seconds. Correct first-pass requested work, evidence, scope, wall time and questions. An appropriate question is completion of the next decision only. Grade ancillary accuracy and exact form separately. Record automated corrections and raw pre-check proposals. No human votes. Count cached tokens, all engine calls and any overlap. A cancellation on the deadline is an incomplete job even with correct intermediate reasoning.',
      limitations='No shared memory, external services or user data. Synthetic project scope. Active paths, cache position and generation variance may vary. Upper-level search and image workspaces inert. One trial per cell. Generality requires new families. App settings unchanged.',
      deadline=90,order=TRIALS,projects=JOBS,code={p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in inputs})
def lock():
    p=OUT/'protocol.json';s=settings()
    if p.exists():assert load(p)==s,'Predeclared input changed'
    else:save(p,s)
    return s
def exercise():
    n=0
    for cap,b,over,per,net in product([71,83,101],[67,79,108],[1,7,11],[1,5,6],[True,False]):
        raw=ticket(cap,b,net,over,per,10,'g','box')
        valid=[i for i in range(150) if i*per+over<=cap and i*per+(0 if net else over)<=b]
        for v,ok in product([max(valid)-1,max(valid),max(valid)+1],[False,True]):
            flag=check([raw],f'Max {v} | '+('yes' if ok else 'no'))
            assert (flag['status']=='consistent')==(v==max(valid) and ok==(10 in valid))
            n+=1
    for snippet in (raw[:-3],raw.replace('g','s',1),raw+'\nProposed count 4'):
        assert check([snippet],'Max 1 | yes')['status']=='no_complete_ticket'
    assert check([raw],'I have no reliable maximum.')['status']=='unparsed_proposal'
    print('Checker fixtures',n,'plus abstention controls')
    return n
if __name__=='__main__':exercise()
