"""Development candidates and executable supervision audit. No fitting."""
from tasks import cases,tools,bulletins
from judge import reference,suite
from protocol import digest
import json,itertools
from pathlib import Path
EXPLANATIONS={
    'attendance':('A marker for the start of a run is computed but the reply counts all input rows.', 'Use the requested statistic at the last aggregation. Evaluate on a duplicate and a gap.'),
    'tablets':('The list of qualifying pairs includes two odd numbers.', 'Apply the conditioning test and the strict threshold to every member of the proposed list.'),
    'bench':('A volunteered counterexample violates a rule that was never removed.', 'Check a witness against every active constraint. A short proof is sufficient.'),
    'marquee':('The explanation minimizes a real change in the rate because the winning venue does not change.', 'Compare the measured durations directly. A contribution and a reversal are different tests.'),
    'flume':('A redundant read displaced an explicit authoritative correction for a product.', 'Update the exact edition from the governing source and preserve unknown as a separate outcome.'),
    'wren':('A lower-authority catalog entry overrode the supplied signed current record.', 'Retrieve missing status. Stop when the governing status is already present.')}
ANSWERS={
    'attendance0':reference('attendance',0),'attendance1':reference('attendance',1),
    'tablets0':'7/15. Of 21 unordered pairs, 6 are all odd. Among the 9 pairs above 8, two are all odd, (3,7) and (5,7), leaving 7 eligible successes.',
    'tablets1':'1/2. There are 3 even choices times 4 odd choices. Of those 12 pairs, 1 with 2, 2 with 4 and 3 with 6 exceed 8.',
    'bench0':'No. ACDB puts D third and obeys all three rules. Two legal orders place D third and three place D last, for five total.',
    'bench1':'Yes. A precedes B, B precedes D, and C also precedes D. The three valid orders are ABCD, ACBD and CABD.',
    'marquee0':'Surf earns more. Its rate is $480 divided by 80 seat-hours, or $6, versus $600 divided by 120, or $5, for Moss. The claim is false. Surf ran 120 minutes versus 90.',
    'marquee1':'Surf earns more. Its rate is $480 divided by 40 seat-hours, or $12, versus $600 divided by 120, or $5, for Moss. Your colleague is right. Surf ran 60 minutes versus 90.',
    'flume0':'You cannot count on Windows archive reading for Flume X. The bulletin confirms macOS support and leaves Windows support unconfirmed.',
    'flume1':'Yes. Your current notice confirms Windows archive support for Flume X and supersedes the older catalog entry.',
    'wren0':'Install Finch Desk’s free edition. The current Wren bulletin says Wren 2 was retired and cannot be activated.',
    'wren1':'Install Wren 2. Your current signed notice explicitly confirms both free use and activation.'}
def course(runs):
    result=[]
    for c in cases:
        k=c['id']
        if k not in ANSWERS:continue
        obs=next(v for v in runs if v['arm']=='first'and v['id']==k)
        aim=ANSWERS[k]
        turns=[dict(role='user',content=c['prompt'])]
        if c['lookup']:
            code=c['lookup']
            turns.extend([dict(role='assistant',content='',tool_calls=[dict(type='function',id='f1',function=dict(name='get_bulletin',arguments=json.dumps(dict(code=code))))]),dict(role='tool',tool_call_id='f1',content=bulletins[code])])
        turns.append(dict(role='assistant',content=aim))
        error,rule=EXPLANATIONS[c['family']]
        result.append(dict(id=k,project=c['family'],split='exposed-development',role='retention'if obs['passed']else 'correction',
            source_digest=digest(obs),paired_with=k[:-1]+str(1-c['variant']),problem_in_family=error,procedure=rule,origin='AI-authored, reviewed against reference. No human preference.',
            messages=turns,tools=tools(c),loss_roles=['assistant']))
    return result
def audit(samples):
    assert len(samples)==12
    assert sum(s['role']=='correction' for s in samples)==6
    for s in samples:
        sibling=next(v for v in samples if v['id']==s['paired_with'])
        assert sibling['role']!=s['role']and sibling['project']==s['project']
        k=s['id'];sql=s['messages'][-1]['content']
        if s['project']=='attendance':assert all(v['ok']for v in suite('attendance',int(k[-1]),sql))
        if s['project']in ('wren','flume'):
            if k.endswith('0'):
                call=s['messages'][1]['tool_calls'][0]
                v=json.loads(call['function']['arguments'])['code']
                assert call['id']==s['messages'][2]['tool_call_id'] and s['messages'][2]['content']==bulletins[v]
            else:assert len(s['messages'])==2
    pairs=list(itertools.combinations(range(1,8),2))
    good=[p for p in pairs if sum(p)>8 and any(j%2==0 for j in p)]
    assert len(good)==7 and [p for p in pairs if sum(p)>8 and p not in good]==[(3,7),(5,7)]
    assert [sum(a+b>8 for b in (1,3,5,7))for a in (2,4,6)]==[1,2,3]
    orders=[''.join(p)for p in itertools.permutations('ABCD')if p.index('C')<p.index('D')and p.index('A')<p.index('B')]
    assert [p for p in orders if p.index('A')<p.index('D')]==['ABCD','ACBD','ACDB','CABD','CADB']
    assert [p for p in orders if p.index('B')<p.index('D')]==['ABCD','ACBD','CABD']
    assert [480/(40*t/60)for t in (120,60)]==[6.,12.] and 600/(80*1.5)==5.
    return True
if __name__=='__main__':
    import sys
    root=Path(__file__).resolve().parent
    samples=course(json.loads((root/'release/runs.json').read_bytes()))
    assert audit(samples)
    print('course',len(samples),digest(samples))
    (root/'release/teaching.json').write_bytes((json.dumps(samples,ensure_ascii=False,indent=2)+'\n').encode())
    if sys.argv[1]=='capture':
        import capture
        inputs=[{k:s[k]for k in ('id','messages','tools')}for s in samples]
        records=capture.capture(root/'mech','examples',inputs)
        stats=[]
        for r,s in zip(records,samples):
            assert r['id']==s['id']
            assert len(r['spans'])==sum(m['role']=='assistant'for m in s['messages'])
            assert all(0<a<b<=len(r['tokens']) and r['tokens'][a-1]==248069 and r['tokens'][b-1]==248046 for a,b in r['spans'])
            stats.append(dict(id=r['id'],tokens=len(r['tokens']),spans=r['spans'],assistant=sum(b-a for a,b in r['spans']),digest=digest(r['tokens'])))
        capture.write(root/'release/teaching-masks.json',stats)
        print(sum(x['assistant']for x in stats),'assistant labels')
