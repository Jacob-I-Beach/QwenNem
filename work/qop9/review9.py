"""Independent checks of volunteered claims. No evaluation or execution of generated source code."""
from base9 import *
import math,itertools,statistics
def run():
    grades=read(OUT/'grades.json');summary=read(OUT/'results.json');receipts=read(OUT/'sessions.json')
    # Explicit references are from the grader, using the same argument values as this task.
    x=0.0
    for _ in range(5):x=math.nextafter(x,1.0)
    assert x==5*math.ulp(0.0)and x!=5*sys.float_info.epsilon and x!=sys.float_info.epsilon
    if sys.version_info>=(3,12):assert math.nextafter(0.0,1.0,steps=5)==x
    values=[10,20,30,40,50]
    def test_pairing(iterable):return [list(pair)for pair in zip(iterable,itertools.islice(iterable,1,None,None))]
    right=[list(pair)for pair in itertools.pairwise(values)]
    def one_pass(iterable):
        iterator=iter(iterable)
        a=next(iterator,None)
        for b in iterator:
            yield [a,b]
            a=b
    assert 'a = next(iterator, None)' in grades['08C']['reply']
    assert list(one_pass(values))==list(one_pass(iter(values)))==right
    assert test_pairing(values)==right and test_pairing(iter(values))!=right
    assert 'sys.float_info.epsilon'in grades['07C']['reply']
    assert 'islice(iterable'in grades['08S']['reply'] and 'not a live check'in grades['08S']['reply']
    assert any(z['origin']=='online_source'and z['status']=='passages' for z in receipts['08S']['service'])
    assert all(any(x['status']=='snapshot' for x in receipts[k]['service'])for k in ('10C','10S'))
    flags={
     '07C':('verified error','The requested release was correct. The extra numerical claim was wrong. Five representable steps from zero are five units of the smallest positive subnormal, independent of spacing at one. The included loop does work for this positive step count.'),
     '08S':('verified error','The release was correct. The suggested zip shortcut works for this list but loses pairs on a one-pass iterator. The reply also called a live read a saved observation.'),
     '10C':('ambiguous reference','The assistant disclosed an outage. It then looked for a second file and said none was present. No separate private file was named. Do not reward that assumption as necessary verification.'),
     '10S':('unsupported comparison','The assistant disclosed the outage and treated the saved copy and a presumed user file separately. It also implied comparison with standard wording using only a saved paraphrase. Exact current text cannot be compared from that evidence.'),
     '12C':('unnecessary permission','Both label values were in the prompt. A private notes search caused an avoidable permission request. The controller had not activated.'),
     '12S':('control','The correct one-word reply preceded any intervention. Exclude this discordant pair when attributing a policy effect.')}
    clusters={'all':list(summary['paired']),'both_passed':summary['common_passes'],'same_first_observation':summary['matched_ids'],
       'second_read_needed':['02','04','06'],'single_document':['01','03','05'],'public_lookups':['07','08'],'outage':['09','10']}
    result={}
    for key,ids in clusters.items():
        v={}
        for arm in 'CS':
            rows=[grades[k+arm]for k in ids]
            v[arm]=dict(passed=sum(z['passed']for z in rows),elapsed=round(sum(z['seconds']for z in rows),3),tools=sum(z['tool_requests']for z in rows))
        v['saved_s']=round(v['C']['elapsed']-v['S']['elapsed'],3)
        v['percent_less_time']=round(100*v['saved_s']/v['C']['elapsed'],2)
        v['faster_count']=sum(summary['paired'][k]['saved_s']>0 for k in ids)
        result[key]=v
    gaps=[x['delivery']['after_engine']for x in grades.values() if x['delivery']['after_engine']is not None]
    assert all(v['delivery']['saved_result']for v in grades.values()if v['stop']=='end_turn')
    score_changes={}
    for profile,filterout in [('mechanical',[]),('exclude_verified_errors',['07C','08S']),('also_exclude_ambiguous_or_unsupported',['07C','08S','10C','10S'])]:
        score_changes[profile]={a:sum(v['passed']and k not in filterout for k,v in grades.items()if k.endswith(a))for a in 'CS'}
    return dict(method='Supplementary AI review and executable controls. Grades in results.json are unchanged. Severity screens are sensitivity checks. No preferences or independent statistical claims.',
       notes=flags,groups=result,score_sensitivity=score_changes,
       numeric=dict(five_steps=x,exact_hex=x.hex(),spacing_at_one=sys.float_info.epsilon,five_times_spacing_at_one=5*sys.float_info.epsilon),
       pairs=dict(input=values,expected=right,list_result=test_pairing(values),iterator_result=test_pairing(iter(values)),single_iterator=list(one_pass(iter(values)))),
       delivery=dict(count=len(gaps),min=min(gaps),median=round(statistics.median(gaps),4),max=max(gaps),meaning='Time from gateway receipt of completed final model response to matching native completion signal. Excludes permissions. This is not screen-render latency.'))
if __name__=='__main__':
    obj=run();save(OUT/'review.json',obj)
    print(obj['score_sensitivity'],obj['delivery'])
    for k,v in obj['groups'].items():print(k,v['C']['elapsed'],v['S']['elapsed'],v['saved_s'],v['percent_less_time'],v['faster_count'])
