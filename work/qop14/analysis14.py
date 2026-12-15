"""Pure CPU analysis of the matrix, including time for prefill, copying and decoding."""
from paths14 import *
import grade13 as g,screen14 as s
mean=statistics.mean
med=statistics.median
def link(arm):
    events=arm['events'];out=[];i=1;j=0
    for r in arm['rows']:
        visit=dict(tag=r['tag'],new=r['input_count'],cache=r['cache'],first=r['first_text'],wall=r['wall'],decode=r['decode_s'],generated=r['output_count'],slots=arm['config']['slots'],readslots=arm['config']['slots'],switch=0,pool=0,host=0,local=0,held=0,transferred=0,miss=False,method='static',payload=r['payload'],reply=r['reply_sha'])
        if events:
            e=events[i];i+=1
            retry=0
            if e['event']=='retry':
                retry=1;e=events[i];i+=1
            assert e['new']==r['input_count'] and e['reused']==r['cache']
            if e['event']=='keep':
                visit.update(method='keep',slots=e['slots'],readslots=e['slots'])
                assert e['new']<events[0]['threshold']
            else:
                assert e['new']>=events[0]['threshold']
                if e['event']=='in':
                    f=events[i];i+=1
                    assert f['event']=='out'and f['pos']==r['prompt_tokens']and f['chunk']==events[0]['small']and e['chunk']==4096
                    count=2+retry
                    visit.update(switch=e['total_ms']+f['total_ms'],pool=e['pools_ms']+f['pools_ms'],slots=f['slots'],readslots=e['slots'],method='resize')
                else:
                    assert e['event']=='skip';visit.update(method='skip',miss=True)
                    count=(2+retry if e['reason']=='postcheck'else 0)
                copies=arm['pools'][j:j+count];j+=count
                assert len(copies)==count
                for c in copies:
                    assert c['partial']==arm['profile']['partial']
                    if not c['fallback']:assert c['host']+c['local']+c['held']==c['after']
                    else:visit['miss']=True
                if e['event']=='in':
                    assert e['bytes']==copies[-2]['after']==f['bytes0']and f['bytes']==copies[-1]['after']
                for x in ('host','local','held'):visit[x]=sum(q[x]for q in copies)/2**20
                visit['transferred']=sum(q['copied']for q in copies)
        out.append(visit)
    assert (not events or i==len(events))and j==len(arm['pools'])
    return out
def screen(ds,fixtures=None):
    checked=g.assess(ds)
    jobs=fixtures if fixtures is not None else s.inputs()
    table={};raw={}
    assert set(ds['conditions'])==set(s.ORDER)
    for name,w in ds['conditions'].items():
        rr=link(w)[1:]
        by={r['tag']:r for r in w['rows']}
        assert len(rr)==19
        raw[name]=rr
        for x in rr:
            tag=x['tag'];r=by[tag]
            if tag.startswith('memo'):
                x['ok']=r['answer'].strip()==jobs[tag]['expected']and r['input_count']==int(tag.split('-')[1])
            else:x['ok']=g.correct(r)
        switched=[x for x in rr if x['method']=='resize']
        grade=[x['ok']for x in rr if x['ok']is not None]
        assert len(grade)==18
        cold,warm,prose=rr[-3:]
        assert cold['new']==32768 and warm['cache']>=32760 and prose['cache']>=32760
        mids=[v for v in rr if 1024<=v['new']<=3071]
        total=sum(x['wall'] for x in rr)
        n=len(switched)
        assert n+sum(x['method']=='skip'for x in rr)==(sum(x['new']>=w['profile']['threshold'] for x in rr)if w['profile']['standby']else 0)
        table[name]=dict(wall=total,passed=sum(grade),n=len(grade),switches=n,miss=sum(x['miss']for x in rr),
            mid_first=mean(x['first']for x in mids),memo_wall=sum(x['wall']for x in rr[:-3]),
            cold_s=cold['first'],warm_s=warm['first'],decode=(cold['generated']+prose['generated'])/(cold['decode']+prose['decode']),
            answer_tokens=cold['generated']+prose['generated'],med_ms=med(x['switch']for x in switched)if n else None,
            med_pool=med(x['pool']for x in switched)if n else None,
            med_host=med(x['host']for x in switched)if n else None,med_device=med(x['local']for x in switched)if n else None,
            med_slots=med(x['slots']for x in switched)if n else None,
            switch_cost=sum(x['switch']for x in switched)/1000,host_gib=sum(x['host']for x in switched)/1024)
    assert all(len({v[i]['payload']for v in raw.values()})==1 for i in range(17))
    pairs={}
    for old,new in [('low','lowpart'),('mid','midpart')]:
        subset=[(a,b)for a,b in zip(raw[old],raw[new],strict=True)if a['method']==b['method']=='resize']
        pairs[old]=dict(host_saved_pct=100*(1-table[new]['host_gib']/table[old]['host_gib']),
                         wall_saved=table[old]['wall']-table[new]['wall'],matched_n=len(subset),
                         quicker=sum(b['switch']<a['switch']for a,b in subset),
                         paired_ms=med(a['switch']-b['switch']for a,b in subset),identical_replies=sum(a['reply']==b['reply']for a,b in subset))
    eligible=sorted([k for k,d in table.items() if d['passed']==18 and not d['miss']and d['switches']],key=lambda k:table[k]['wall'])
    return dict(table=table,comparisons=pairs,interaction=pairs['mid']['wall_saved']-pairs['low']['wall_saved'],eligible=eligible,chosen=next((k for k in eligible if k.endswith('part')),None),requests=raw)
