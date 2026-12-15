"""Human-readable interpretation of this single run, contingent on the saved checks."""
from paths13 import *
def draft():
    result=read(OUT/'long-results.json')
    a,b=[result['results'][k]for k in 'AB']
    assert {k for k,v in a['tests'].items() if not v}=={'retention'}and b['passed'] and not result['passed']
    assert a['measurements']['static2']['fields']==a['measurements']['compact']['fields']==[True,True,False]
    assert a['measurements']['static4']['fields']==[True,True,True] and all(v['fields']==[True,True]for v in b['measurements'].values())
    short=read(OUT/'threshold-results.json')['table']
    assert all(v['exact']==16 for v in short.values())and round(short['early']['mid_s'],2)==2.67
    return dict(
      intro='On two 128K documents the dynamic build matched the large batch’s start time within half a second and wrote 9–10% faster than that setting. It missed one calculation the large batch solved.',
      decision='Keep the ordinary 2,048 setting. The memory mechanism worked, but the candidate failed the prespecified quality requirement. It also exposed a slowdown for medium inputs. These are results for a text-only research build on the desktop.',
      A='All three configurations returned the signed codes in order and identified the bridge. Only static 4,096 got both the total and the site right. Static 2,048 gave 1,505 and Linden Ridge. Dynamic gave 1,595 and Linden Ridge, despite listing the correct operands.',
      B='All three settings used the signed update and recovered the old value. Dynamic prose ran at 95.06% of static 2,048. Passing by 0.06 percentage points is weak evidence for a repeatable speed floor.',
      size='Moving the switch to 1,024 cut the mean first-text time from 4.59 to 2.67 seconds on the affected sizes, a 42% reduction. Static 2,048 took 2.60 seconds and static 4,096 took 2.33. The earlier switch cost time against 2,048 at 1,024–2,048 and saved time at 2,560–3,071. The short test measured seven-token answers. It cannot tell us which rule wins on much longer replies.',
      hardware='Compare keeping 2,048 ready and expanding only above a full batch with the earlier 1,024 switch on the 512 configuration. Measure partial cache resizing that keeps frequently used experts in place during a transition. Instrument movement and correctness separately.',
      next='First compare a 2,048 standby workspace that expands above 2,048 uncached tokens with the earlier 512-based rule. Most measured switch time was spent rebuilding expert storage. A candidate optimization is to preserve a fixed subset of the most-used experts and resize just the remaining pool. Charge for all changed addresses, graph capture and cache refill. Separately test an independent calculation check on fresh long-document tasks, including cases where the original answer is already right. Require preserved evidence, no extra unnecessary checks and correct handoffs under normal Desktop settings before changing the default.')
if __name__=='__main__':
    v=draft()
    v.update(read(H/'observations.json'))
    save(OUT/'interpretation.json',v)
