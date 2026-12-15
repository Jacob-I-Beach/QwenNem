"""Isolate expert initialization from restoring state at project boundaries in the real Desktop agent."""
from paths19 import *
import desktop19 as desk,service19 as s,projects18,tempfile,collections
st=s.st
ORDER=['81','66','63','82']
ARMS={'A':'adaptive','B':'warm','C':'blankreset','D':'reset'}
LAUNCH=['Af','Dr','Bf','Cr','Cf','Br','Df','Ar']
def tasks():
    v=projects18.cases()
    return {'63':v['63'],'66':v['66'],
        '81':dict(files={'finish.md':'Final client signoff for order H19. Use moss. Indigo is the cancelled draft.','order.txt':'finish=indigo\nsize=A6\n','old/order.txt':'finish=indigo\nsize=A6\n'},
         prompts=['For H19, use the client decision in finish.md to update only the finish line in order.txt. Keep the size and archived copy intact. Tell me the final finish.']),
        '82':dict(files={'notes.txt':'A sample queue had 42 jobs at 10:00. Five were completed by 10:30. The final count of 37 at 10:30 already reflects them. No new arrivals.'},
         prompts=['According to notes.txt, how many jobs were still waiting at 10:30? Just the number. Leave the record alone.',
                  'Correction for this question only. Three new jobs arrived at 10:31. How many are waiting at 10:32, with no other changes? Just the number. Keep the file unchanged.'])}
def plan():
    return freeze(OUT/'daily-plan.json',dict(cases=tasks(),arms=ARMS,order=ORDER,launch=LAUNCH,
      change='Before live use, place the scratch profiles in a new, empty OS temp folder so that the project directory name is absent from the model input. The same location is used across all arms.',
      prior=sha(PRIOR/'desktop-plan.json'),profile=sha(O/'Qwen4-activation-stability/numerical-set.f32'),engine=sha(LAST/'study.exe'),
      source={q:sha(H/q)for q in ('server19.py','service19.py','desktop19.py','factor19.py')},
      predictions=['Restoring the original table and decayed counters before a new project will stabilize the complete first-logit fingerprint across order, within each start.','A numerical start could affect choice, delivery and timing separately from restoring state. Expect less dependence on the starting set after earlier jobs when adaptation is continuous.','Allowing 4096 MiB parked state should reduce full main-prompt rereads after a helper versus the previous test. The matched synthetic transport test supplies the causal control for this setting.'],
      design='One main process per condition and order, original SC117, Q8 context, 135168 positions, prefill chunk 2048, 8 workers, MTP1, 4096 MiB host parking budget checked from running executable. Same 1600 MiB research cap for 963 GPU expert slots. A/B continuous adaptation, C/D restore at project start. A/C start with no disk profile, B/D with the synthetic numerical preload. First project in each order should have no prior switches to restore. Use the normal slot erasure interface before each project and leave helper and follow-up caching active. Check actual prefix use. Same workspace path, file bytes and native guide. Temperature zero and Extra High with 896 thinking and 1536 total tokens per main call. 90 s per user turn. No operator answers or approvals. Reverse within each cell. Four project families, two previously exposed and two fresh. Never count runs as independent families.',
      grade={'63':'Read authoritative synthetic bulletin, give February 16 2027 and full link. No edits.','66':'See availability, ask which of satin or linen, no premature write.','81':'Read the decision. Exact replacement finish=moss in the active order only. Name moss.','82':'Read the record, 37 then 40 with no file changes. Grade standalone numbers with limited emphasis normalization. Record content separately.'},
      endpoints='Primary stability is equality of first main logits between orders, after verifying input identity, plus complete delivery. Compare actions, final handoffs, regressions, elapsed time, startup and helper costs. Report first-job placebo and conditional effects by starting state. Exact full reply is secondary because tool observations may change. Distinguish timeouts and false claims. No automatic promotion or weight decision based solely on four families.'))
def setup(root):
    desk.install(root)
    # Stable identifiers inside physically independent profiles. Clear only the active prompt slot.
    assert not (H/'pause').exists()
def run():
    print('Protocol',plan(),flush=True)
    marker=H/'builds/factor-root.txt'
    if not marker.exists():marker.write_text(tempfile.mkdtemp(prefix='run-'),encoding='utf8')
    root=Path(marker.read_text('utf8')).resolve(strict=True)
    assert root.parent==Path(tempfile.gettempdir()).resolve() and re.fullmatch(r'run-[a-z0-9_-]{8}',root.name)
    assert root.resolve()==root and not list(root.iterdir())
    setup(root)
    dest=H/'sessions';dest.mkdir(exist_ok=True)
    with st.reserve('agent')as d:
        for tag in LAUNCH:
            if (OUT/('agent-'+tag+'.json')).exists():continue
            order=ORDER if tag[1]=='f'else ORDER[::-1]
            tests=[k+tag for k in order];p=d/tag
            assert not p.exists()and not any((dest/(k+'.json')).exists()for k in tests)
            with s.serve(p,ARMS[tag[0]])as z:
                assert z['config']['cache_ram']==4096
                desk.ACTIVE.clear();desk.ACTIVE.update(z)
                desk.drv.e.batch(dest,tasks(),tests,True,limit=15)
                st.idle()
                assert all((dest/(k+'.json')).is_file() for k in tests)
            record=s.inspect(p);record.update(tags=tests,at=now())
            save(OUT/('agent-'+tag+'.json'),record)
            print('Completed',tag,len(record['records']),'calls',now(),flush=True)
    print('Finished factorial',now(),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
