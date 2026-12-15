from fresh import *
import gate,judge
def protocol():
    scripts=[HERE/(k+'.py') for k in ('routes','native','run','fresh','judge','gate','archive','precommit')]
    scripts+=[PREV/'receipt.py',PREV/'checker.py',ROOT/'work/sv1/scope.py',ROOT/'work/qwen4-tool-catalog/native_test.py',ROOT/'work/qwen4-tool-catalog/test_scope.py',ROOT/'outputs/Qwen4-local/state/qwen-desktop-profile/settings.json',ROOT/'outputs/Qwen4-local/state/qwen-desktop-profile/QWEN.md',ROOT/'outputs/Qwen4-local/runtime/rustingstrata.exe']
    return dict(date='2026-12-12',goal='Does checking model proposals before escalating preserve correct work and save actual time on fresh development projects?',
        primary='12 prompts, 10 named families, three native Desktop policies A, F and S. Six calculation prompts additionally get H for a matched control. 42 separate real native sessions, 90 s per submitted job, no retries from timeouts. Same case seeds, daily model and tool schemas. Variable cache and temporary directories. No prior training reserve or natural chats.',
        policy={'A':'Ordinary Extra High.','F':'Previous fast route and first-header substitution checker, retaining one repair attempt. Original checker recognizes its own text grammar only.',
        'S':'Same cheap agent as F. At final response, verify every explicit maximum claim on supported records from the prompt or observed file only. Deliver the sole certified candidate through the CPU renderer. Trigger the separate Extra High reply on missing or unsupported numerical evidence, explicit signal, selected numerical questions, or failed one-word or one-sentence form. Otherwise deliver directly.',
        'H':'Same fast stage and same verification/rendering code as S, except always invoke separate Extra High before delivering the six quantitative cases. This is the main comparison for the cost of escalation.'},
        boundary='No task identifier or grading key is used in the selection rule. No intervention occurs before the agent chooses to finish. No unseen note is injected. No agent-written program is executed by a host shell. The transient agent has the standard scoped tools, notes and synthetic offline sources, no ordinary personal history. UI suggestions suppressed. All response streams buffered. The CPU renderer is limited to explicit typed count requests. An unverified deep answer can still be wrong and is subject to the same grade.',
        score='Grade requested delivery, visible contradictions, scope, adequate evidence, final state and correctness. Primary unit is a delivered task, or a targeted question on the unwritten preference only. Separately count 11 answerable jobs. Count any earlier wrong visible recommendation separately. Include tool activity, timeouts and the true elapsed time from submission to result or question. Use original control F and A for the mixed suite, plus S versus H on six numerical tasks. No default promotion on this small study.',
        prediction='Expect S to save time without dropping a supported answer against H when a complete record yields one supported candidate. On the two questions outside the structured grammar, S may spend similar time to H. A failure to ask when the user owns a fact, or an unverified file change, remains a failure independently of speed.',
        budget='Zero rental. Hold driver, hardware and IQ4_XS constant. Human exposure and blind preferences are not implied by a lead grade.',
        projects=JOBS,criteria=judge.RULES,order=TRIALS,checksums={p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in scripts})
def commit():
    judge.test();gate.tests()
    for key in ['01S','02S','01H','02F','04S','11S','09A']:
        r=load(HERE/'smoke'/(key+'.json'))
        assert r['mode']=='scripted' and r['completed'] and not r['errors']
    q=protocol();p=OUT/'protocol.json'
    if p.exists():assert load(p)==q
    else:save(p,q)
    print('Locked',len(q['order']),'trials',len({x['family'] for x in JOBS.values()}),'families',flush=True)
if __name__=='__main__':commit()
