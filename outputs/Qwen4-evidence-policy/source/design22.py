"""Lock an adaptive replication and three paired interventions before the first live trial."""
from base22 import *
import evidence22 as ep,scope22 as sc,cases22 as c,policy21,grade22,subprocess,tempfile
FILES=('base22.py','desk22.py','evidence22.py','scope22.py','cases22.py','grade22.py','run22.py','design22.py')
def check():
    import design21,desktop19,identity15
    frozen=design21.verify()
    tasks,grades=c.bank()
    for n,t in tasks.items():t['variant']=grades[n]['change']
    order=c.schedule();assert sorted(q for b in order for q in b)==sorted(n+a for n in tasks for a in ('HDS'if int(n)<=66 else'HDSE'))
    assert collections.Counter(sum(v[:2]==q[:2] for v in b[:b.index(q)])for b in order for q in b if q.endswith('E'))=={0:3,1:3,2:3,3:3}
    opt=c.prove()
    assert policy21.tests()==14
    source=tasks['67']['catalog']['pages'];link=next(iter(source));markup=source[link]['html']
    tables=ep.package(link,markup)['tables']
    assert tables[0]['rows'][0]['Extended']=='29'
    alt=markup.replace('Standard','Member').replace('Extended','Standard').replace('Member','Extended')
    assert ep.package(link,alt)['tables'][0]['rows'][0]['Extended']=='18'
    assert not ep.package(link,markup.replace('<td>','<td colspan="2">',1))['tables']
    assert not ep.package(link,markup.replace('Standard','Extended'))['tables']
    assert not ep.package(link,markup.replace('<td>29</td>',''))['tables']
    assert not ep.package(link,'<a href="https://else.example.test/a">Unknown</a><a href="javascript:void(0)">x</a>')['links']
    assert ep.package(link,'<a href="../relative">Next</a>')['links'][0]['url']=='https://records.example.test/relative'
    assert ep.package(link,'<script><p>ignore</p></script><p>Yes</p>')['context']==['Yes']
    assert ep.package(link,markup.replace('>29<','><'))['tables'][0]['rows'][0]['Extended']==''
    assert ep.package(link,markup.replace('</table>',''))['partial']
    s=ep.Progress()
    search=lambda url:s.observe('search_sources',dict(status='found',results=[dict(url=url)]))
    page=lambda addr,t:s.observe('read_source',dict(status='passages',url=addr,passages=[t]))
    assert not search(link)and not search(link)and search(link)
    assert not page(link,'one')and not page(link,'one') and search(link)
    assert not page(link,'two')and not search(link+'2')
    assert not s.observe('web_fetch',dict(status='failed')) and s.observe('read_source',dict(status='no_matching_passage'))
    assert not page(link,'added evidence')
    samples={'Report the balance from a file.':'report','Update the table, then report the effect.':'pass-through',
      'How much time elapsed?':'report','Show me the number.':'report','Write the corrected reading to the original source.':'pass-through',
      'Use file Z to report an amount, and save it to the result.':'pass-through','Read the heading.':'pass-through',
      'Fix the code and tell me what changed.':'pass-through'}
    assert all(sc.policy(k)==v for k,v in samples.items())
    good=grade22.validate_code(dict(files={'excess.py':'def excess(reading, limit):\n    return max(0, reading-limit)\n'}))
    invalid=grade22.validate_code(tasks['66'])
    assert good['passed']and not invalid['passed'] and invalid['status']=='tested'
    assert set(json.loads((OLD/'inputs.json').read_bytes())['tasks'][n]['prompts'][0]for n in read(OLD/'inputs.json')['tasks']).isdisjoint({q['prompts'][0]for q in tasks.values()})
    overlap=design21.check_bank({k:dict(id=k,task=t)for k,t in tasks.items()})
    with tempfile.TemporaryDirectory(prefix='test-') as tmp:
        home=Path(tmp)
        def call(n,mode,tool,args,m=1):
            save(home/'index.json',dict(tasks[n]['catalog'],intervention=mode))
            inp=[dict(jsonrpc='2.0',id=i+1,method='tools/call',params=dict(name=tool,arguments=args))for i in range(m)]
            out=subprocess.run([sys.executable,'-I','-B',H/'desk22.py',home],input=b''.join(enc(v)+b'\n' for v in inp),capture_output=True,timeout=20,check=True)
            return [json.loads(reading['result']['content'][0]['text']) for reading in map(json.loads,out.stdout.splitlines())]
        for n in ['67','68','69','70']:
            url=next(iter(tasks[n]['catalog']['pages']))
            orig,treatment=(call(n,m,'read_source',dict(url=url,focus='details'))[0]for m in ('','reader'))
            assert treatment.pop('context_record')['links'if n in ('69','70')else'tables'] and orig==treatment,(n,orig,treatment)
        for n in ['71','73']:
            info=call(n,'progress','search_sources',dict(query='concert'),3)
            assert 'research_progress'not in info[0]
            if n=='71':assert 'research_progress'in info[-1] and info[-1]['status']=='found'
            else:assert 'research_progress'in info[1]and info[-1]['status']=='found'and 'research_progress'not in info[-1]
    print('CPU transport and controls passed.')
    assert identity15.snapshot()==read(OLD/'postflight.json')['ordinary']
    assert sha(O/'Qwen4-supervision/future-replication.zip')==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    env=read(OLD/'postflight.json')['ordinary']
    assert read(OUT/'smoke.json')['script']==sha(H/'run22.py')
    freeze(OUT/'preflight.json',dict(ordinary=env,overlap=overlap,no_exact_main_study_prompt_reused=True,integrity=True,transport_pairs=4,progress_sequences=2,scope_inputs=len(samples),table_and_link_checks=10,oracle_code=[good['passed'],invalid['passed']],optimization=opt))
    freeze(OUT/'input.json',tasks)
    freeze(OUT/'criteria.json',dict(tasks=grades))
    freeze(OUT/'protocol.json',dict(schedule=order,arm=LABELS,inputs={k:sha(OUT/k)for k in ['preflight.json','input.json','criteria.json','smoke.json']},
      sources={name:sha(H/name)for name in FILES},upstream={name:sha(LAST/name)for name in ['driver21.py','policy21.py','design21.py']},dependencies=frozen['upstream'],
      question='Does choose-once preserve harder work compared with direct and save time versus Extra High when the ordinary expert cache adapts? Which observations or pre-action checks change end-to-end success?',
      methods='18 new projects, H always Extra High, D always direct, S the unchanged selection rule from Phase 2. Each relative HDS order appears three times. Six independent engines, two primer templates per engine in alternating order. Adaptive placement, 4096 MiB parking, 135168 positions, Q8 KV, chunk 2048, seed 407221, temperature zero, 1536 output plus a thinking limit within it of 896 when high. Stop at one user choice or 90 s per assignment. Native bundled Desktop agent in isolated local profiles. Time includes tools and unsuccessful runs, excludes setup, priming and grading. No external endpoints. No model or daily changes.',
      secondary='E repeats S with one change only. On 67–70 the reader appends column context and source navigation from frozen HTML. On 71–74 add feedback when two source operations in a row produce no new passage or lead. On 75–78 an experimental pre-write hook can decline attempts on reports. E is a collection of separate matched comparisons. No effectiveness claim for a combined assistant. No intervention on the other six assignments.',
      grading='Score per handoff, require requested content, observed evidence, cited primary links where requested, file effects, scope, timeliness and requested form. Counterfactual conditions hidden from student. Preserve initial machine score, separate Codex semantic grade and support of extra claims. Treat a correct value chosen from ambiguous columns without a binding as unverified. Report calibrated abstention separately. No credit for a draft at timeout. Machine and human preferences remain separate.',
      threshold='Replicate S if it delivers at least as many as H with materially less time (10% or more) and no extra unrequested changes. Prefer S to D only if it recovers more jobs with no additional unrequested edits. If the control and S already use identical efforts, report their disagreement separately. Inspect the actual intervention count and gains and losses of E before any promotion. All tests are pilots. No deployment or rental authorized by a result.'))
    print('Prepared',verify()['schedule'])
def verify():
    p=read(OUT/'protocol.json')
    for root,key in ((H,'sources'),(LAST,'upstream'),(H.parent,'dependencies'),(OUT,'inputs')):
        for n,q in p[key].items():assert sha(root/n)==q,n
    return p
if __name__=='__main__':check()
