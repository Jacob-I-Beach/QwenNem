from base import *
from items import JOBS,order,GROUPS
import controls,assess,sys
def freeze():
    import bridge
    assess.controls()
    p=OUT/'protocol.json'
    sources=[HERE/v for v in ('role.py','adapter.py','bridge.py','archive.py','base.py','controls.py','items.py','assess.py','trial.py')]
    sources+=[HERE.parent/f for f in ('qop5/desktop.py','sv3/native.py','sv1/scope.py','qwen4-tool-catalog/test_scope.py','qwen4-tool-catalog/native_test.py')]
    backend=sha(ROOT/'outputs/Qwen4-local/runtime/rustingstrata.exe')
    assert backend==read(ROOT/'outputs/Qwen4-auto-format/protocol.json')['backend']
    doc=dict(candidate=controls.prefreeze()[0],source={f.relative_to(ROOT).as_posix():sha(f)for f in sources},tasks=JOBS,pairs=GROUPS,trial_order=order(),
       host=dict(runtime=bridge.n.RUNTIME.name,agent=sha(bridge.n.RUNTIME/'lib/cli-entry.js'),profile=sha(bridge.n.nt.BASE/'QWEN.md'),backend=backend),
       design='Nine new paired project families, three independent native sessions per prompt under A, ordinary profile, P, added role instruction, E, same instruction with event receipts. Identical file bytes within each pair. Neutral isolated temporary profiles and project paths. Same stock eight-expert local service and agent tooling. Actual native tool requests, readback and edits. No forced output grammar or extra classification call. No teacher or helper model choosing actions. Real mark of an unfulfilled private choice is a question. Do not answer it for the model.',
       exposure='Order balanced across the six arm permutations and project variants separated. Prompt, cases, score checks and study design fixed before these attempts. All tasks become development material. Never use protected replication reserve. Candidate users get no case labels, answer key, examples or role of the trial. Neutral paths still have changing temporary identifiers.',
       primary='Complete correct delivery within 90 seconds with appropriate evidence, verified byte effects and scope. Score all started trials including interrupted and timed-out tasks. Code fare repair uses a limited arithmetic syntax tree checker with additional small and large inputs. Read before modifying an existing file and read after acknowledged change. Corrections that change intent occur within one user message. Report scoring-rule false positives and negatives in an independent adjudication. Prompt and event version see identical initial additional instructions.',
       additional='Clean delivery is primary success with zero tool calls on four self-contained drafts and only question calls on the private choice. Measure delivered pairs, first action, time, model and tool calls, out-of-scope attempts, losses and failed verifications. Report primary and manual judgments separately. Three arms share one warm local backend with normal expert placement, Q8 at 135168, MTP configured, greedy Extra High, 896 reasoning and 1536 total token ceilings per foreground call. Timing starts at submission, includes tool and model waits, excludes daemon setup. A change in prompt can alter prefix reuse. One sample per arm per project is insufficient to infer a general advantage.',
       daily='No weights, driver changes, profile edits, user chat inspection or external calls. No rental. Do not promote a daily default without transfer and retention controls.')
    if p.exists():
        x=read(p);x.pop('created');assert x==doc
    else:save(p,dict(doc,created=utc()))
    return sha(p)
if __name__=='__main__':
    print('Frozen',freeze(),flush=True)
    if sys.argv[1]=='live':
        import bridge
        bridge.play(True,JOBS,order())
        print('Primary GPU phase complete',utc(),flush=True)
