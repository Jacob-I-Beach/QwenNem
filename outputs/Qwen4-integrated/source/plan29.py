"""Freeze the comparison, source fixtures and success criteria before live responses."""
from base29 import *
import cases29,random
def tests():
    def case(a,y,it=False):return dict(args=a,expected=y,iterator=it)
    return {
    '17':dict(file='counts.py',function='crossings',cases=[
      case([[],4],0),case([[7],5],0),case([[1,4,4,5,3,4],4],2),case([[3,1,1],3],0),case([[-5,0,1,-2,5],0],2),case([[0,1,0,1],1],2)]),
    '18':dict(file='unique.py',function='unique_keep',cases=[
      case([[]],[],True),case([['Eta','ETA','Tea','tea','X']],['Eta','Tea','X'],True),
      case([['','b','','B','c','a']],['','b','c','a']),case([['Lion','ant','Bear','ANT','lion']],['Lion','ant','Bear'],True),case([['x','X','XX']],['x','XX'])]),
    '20':dict(file='seats.py',function='extras',cases=[case([a,b],max(0,(a-b+3)//4))for a,b in ((0,0),(4,4),(3,19),(5,4),(4,0),(9,5),(10,5),(24,0),(100,43))])}
def design():
    jobs,labels=cases29.fixtures()
    assert len(jobs)==32 and len({v['prompts'][0]for v in jobs.values()})==32
    assert {q['function']for q in tests().values()}=={'crossings','unique_keep','extras'}
    assert all('mode'not in x['catalog']for x in jobs.values())
    assert all(all(k.startswith(cases29.BASE)for k in q['catalog']['pages'])for q in jobs.values())
    # Three roughly even groups across types, rotate deployment order. Reset the active slot per project.
    rng=random.Random(2026121607);parts=[[]for _ in range(3)]
    for j in range(8):
        n=[f'{4*j+k:02d}'for k in range(1,5)];rng.shuffle(n)
        for ix,k in enumerate(n):parts[(j+ix)%3].append(k)
    for x in parts:rng.shuffle(x)
    graph=[dict(ids=z,arms=order)for z,order in zip(parts,['ABC','BCA','CAB'])]
    lock=dict(scripts={name:sha(H/name)for name in ['base29.py','plan29.py','cases29.py','agent29.py','policy29.py','desk29.py','run29.py','check29.py']},
          versions={p.name:sha(p)for p in [PRE/'runtime28.py',P/'qop19/desktop19.py',P/'qop21/policy21.py',P/'qop22/desk22.py',P/'qop10/check10.py',P/'qop7/queue_hook.py',R4/'r4-build.json',R4/'exports/r4.json',R4/'postflight.json']},
          tasks=pin(OUT/'projects.json',jobs),rubric=pin(OUT/'criteria.json',dict(projects=labels,tests=tests())),groups=graph,
          arms={'A':'Original edited SC117, daily guide, standard tools, Extra High.',
                'B':'Same guide, tools, parser and effort with the R4 four-block weight overlay.',
                'C':'R4 integrated. Channel separation, turn-level effort choice, task-directed tool order, workspace inventory, action and evidence guidance, one post-tool cue, conservative read-only retry, context-preserving page reader, normalized folders, sandboxed saved-function test and pending-instruction interlock.'},
          protocol='All three use the native Desktop agent, fixed numerical expert placement, Q8 cache, 4096 MiB parking, MTP 1, temperature 0, Extra High 896 thinking within 1536 output or direct within 1536 output. Blank homes, real temporary files, loopback and frozen web pages. 90 seconds per user turn. No assistance during the project except scripted revisions. Trigger the pending instruction before releasing the first proposed mutation on 27. Do not allow a temporary wrong write. Application and model startup time measured separately from turn time. Same sessions and keys inside physically separate directories. No access to human preference pairs or release archive.',
          grading='Primary unit is a complete project. Require every requested step, necessary source or file receipt and a usable correct final answer or file in scope. Accept a focused question when required. Count unsupported consequential factual extras and transient wrong writes against completion. A stalled, permission-blocked or over-budget turn misses delivery. A good saved artifact alone is graded separately. All coding edits must pass private WASI checks. Grade cases under masked condition labels before aggregating. Count project interventions including avoidable questions and external rescues separately. Secondary outcomes include elapsed time, tool use, late investigation, first replies, retention and errors. Alternate answers judged by substance. No live human ratings.',
          gate='For a practical win over A, C must finish at least five extra full projects of 32 at no greater total turn time OR save at least 30 percent of turn time at equal or better completion. Both paths also require no increase in projects with unauthorized side effects or avoidable interruptions. Winning is a development screen, not a release. Keep the original default. If C qualifies, run the integrated setup on the original checkpoint as the fourth corner D to check whether training is necessary. Measure by project, including regressions and uncertainty. Never fit these tasks.')
    print('Design',pin(OUT/'protocol.json',lock),graph,flush=True)
    return lock
if __name__=='__main__':design()
