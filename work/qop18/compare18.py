from paths18 import *
import jobs18 as jobs
def details(arm):
    d=read(OUT/('work-'+arm+'.json'));assert d['config']['test']==arm and d['config']['slots']==963
    seq=jobs.script()
    halves=[[],[]];speed=[];extra=[];entries=[]
    for j,(t,v,m,l)in enumerate(zip(seq,d['rows'],d['records'],d['usage'],strict=True)):
        assert t['id']==v['id'] and v['n']==l['prompt_tokens']and v['out']==l['completion_tokens']and not l['cached_tokens']
        first=m['before'];last=m['after']
        row=dict(v,arm=arm,first=m['logits']['digest'],top=m['logits']['top'],moves=last['swaps']-first['swaps'],
              restored=m['reset']['count'],reset_ms=m['reset']['micros']/1e3,restore_mib=m['reset']['size']/2**20,start=first['hash'],end=last['hash'])
        entries.append(row)
        if 'area'in t:
            row.update(area=t['area'],target=t['target'],ok=jobs.grade(t,v))
            halves[int(j>=15)].append(row)
        elif t['id'].startswith('fixed'):speed.append(row)
        else:extra.append(row)
    f,r=halves[0],halves[1][::-1]
    assert len(f)==len(r)==12 and len(speed)==2 and len(extra)==3
    assert all(a['request']==b['request'] for a,b in zip(f,r))
    assert speed[0]['request']==speed[1]['request']
    def pair(key):return sum(x[key]==y[key]for x,y in zip(f,r))
    def total(k,ls=None):return sum(x[k]for x in (f+r if ls is None else ls))
    def rates(rr):return total('out',rr)/total('decode',rr)
    x=dict(id=arm,same=pair('sha'),same_first=pair('first'),same_top=pair('top'),stable_grades=pair('ok'),same_start=pair('start'),same_end=pair('end'),
       left=total('ok',f),right=total('ok',r),stable=sum(x['ok']and y['ok']for x,y in zip(f,r)),
       seconds=total('wall'),with_history=total('wall',entries),rate=60*total('ok')/total('wall'),length=total('out'),
       caps=sum(v['stop']=='length'for v in f+r),decode_s=total('decode'),read_s=total('read'),decode_rate=rates(f+r),
       moves=total('moves',entries),ms_restore=total('reset_ms',entries),restored=total('restored',entries),
       mib_restore=total('restore_mib',entries),primer_output=[v['out']for v in extra],fixed_output=[v['out']for v in speed],
       equal_rate=rates(speed) if all(x['out']==112 for x in speed)else None,fixed_same=speed[0]['sha']==speed[1]['sha'],
       exact_fixed=[v['sha'] for v in speed],fixed_s=total('wall',speed),fixed_end=[r['end'] for r in speed],
       fixed_rate_each=[v['out']/v['decode']for v in speed],
       reset_max_ms=max(x['reset_ms']for x in entries),run_time=d['process_wall'],start_s=d['config']['start_s'])
    return x,{a['id']:[a,b]for a,b in zip(f,r)}
def analyze():
    stats={};rows={}
    for arm in jobs.test_order():
        stats[arm],rows[arm]=details(arm)
        if arm!='numbers':
            assert all(x[0]['request']==rows['numbers'][k][0]['request']for k,x in rows[arm].items())
    contrasts={}
    for a,b in [('adaptive','reset'),('adaptive','numbers'),('adaptive','story'),('high','low'),('warm','reset'),('warm','wide'),('reset','both'),('wide','both'),('reset','protected'),('numbers','story')]:
        pairs=[(k+str(j),x,rows[b][k][j])for k,ll in rows[a].items()for j,x in enumerate(ll)]
        contrasts[a+'-'+b]=dict(different=sum(x['sha']!=y['sha']for _,x,y in pairs),improved=[k for k,x,y in pairs if not x['ok']and y['ok']],lost=[k for k,x,y in pairs if x['ok']and not y['ok']])
    inter={k:stats['both'][k]-stats['wide'][k]-stats['reset'][k]+stats['warm'][k]for k in ('same','left','right','stable','seconds','with_history')}
    return dict(summary=stats,comparisons=contrasts,interaction=inter,cases=rows)
if __name__=='__main__':
    for k in jobs.test_order():
        if (OUT/('work-'+k+'.json')).exists():
            r,_=details(k)
            print(k,*[round(r[a],3)if isinstance(r[a],float)else r[a]for a in ['same','same_first','left','right','stable','seconds','length','equal_rate','moves','restored','ms_restore']])
    if all((OUT/('work-'+k+'.json')).exists()for k in jobs.test_order()):save(OUT/'work-results.json',analyze())
