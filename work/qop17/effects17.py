"""Score the locked activation comparisons from returned logits. No access to the model or GPU."""
from paths17 import *
from collections import Counter
DEPTH=[8,16,20,22,23,24,25,26,28,32,36,39]
PARTS=['mixer','input','shared','ffn']
def rows(r):return {v['tag']:v['scores']for v in r['rows']}
def audit(raw):
    items=raw['items'];base=raw['baseline'];patch=raw['interventions']
    assert len(items)==len(base)==len(patch) and len(items)%2==0
    expected={f'all{k}'for k in DEPTH}|{f'{a}{k}'for a in PARTS for k in (16,23,24,25,32)}|{'base','restore','sham-state','sham-input','sham-shared','input-axis','shared-axis','input-reverse','shared-reverse','input-control','shared-control'}
    for i,t in enumerate(items):
        x=base[i];z=patch[i];donor=base[i^1];other=items[i^1]
        a,b=rows(x),rows(z);d=rows(donor)
        assert t['id']==x['id']==z['id']and t['labels']==other['labels'][::-1]and t['pair']==other['pair']
        assert x['tokens']==z['tokens']==donor['tokens']and x['suffix']==z['suffix']==donor['suffix']
        assert len(x['suffix'])==t['lag']+1
        assert set(b)==expected and len(z['rows'])==len(expected)
        assert a['base']['labels']==d['base']['labels'][::-1]
        assert a['base']==a['observe']==a['restore']==b['base']==b['restore']==b['sham-state']==b['sham-input']==b['sham-shared']
        if not t['lag']:assert b['all39']['hash']==d['base']['hash']
        for v in b.values():
            assert v['labels']==a['base']['labels'] and abs(v['values'][0]-v['values'][1]-v['margin'])<1.e-4 and v['best']==v['top'][0]
    return True
def avg(v):return statistics.mean(v)
def stats(group,raw=None):
    data=raw if raw is not None else read(OUT/(group+'-activation.json'))
    audit(data)
    results={}
    for skill in ['quantity','decision']:
        pack=[(item,rows(x))for item,x in zip(data['items'],data['interventions'])if item['kind']==skill]
        assert all(pack[j][0]['pair']==pack[j^1][0]['pair']for j in range(len(pack)))
        base=[r['base']['margin']for _,r in pack];den=2*avg(base)
        paired=[j for j in range(0,len(pack),2)if min(base[j:j+2])>0]
        out={};examples={}
        for key in pack[0][1]:
            vals=[r[key]['margin']for _,r in pack]
            shift=[u-v for u,v in zip(base,vals)]
            differences=[(v+w)/2 for v,w in zip(shift[::2],shift[1::2])]
            both=[k for k in paired if vals[k]<0 and vals[k+1]<0]
            out[key]=dict(n=len(vals),mean_margin=avg(vals),mean_shift=avg(shift),median_shift=statistics.median(differences),
                paired_more=sum(z>0 for z in differences),pairs=len(differences),reversal_fraction=None if den<=.0001 else avg(shift)/den,
                both_positive=len(paired),both_reversed=len(both),
                baseline_right=sum(z>0 for z in base),right=sum(x>0 for x in vals),correct_to_wrong=sum(a>0 and b<0 for a,b in zip(base,vals)),wrong_to_correct=sum(a<0 and b>0 for a,b in zip(base,vals)),
                leading=sum(r[key]['best']==r[key]['labels'][0]for _,r in pack),changed_top=sum(r[key]['best']!=r['base']['best']for _,r in pack),
                family={s:avg([shift[j]for j,(it,_)in enumerate(pack)if it['family']==s])for s in sorted({z['family']for z,_ in pack})})
            if key in ('all16','all23','all24','all25','all28','all32','all36','all39','ffn24','shared24','mixer24','input24','input-axis','shared-axis'):
                examples[key]={pack[i][0]['pair']:differences[i//2] for i in range(0,len(pack),2)}
        delta={str(k):out['all'+str(k)]['mean_shift']-out['all'+str(k-1)]['mean_shift'] for k in (23,24,25,26)}
        result_key='shared'if skill=='quantity'else'input'
        metric=out[result_key+'-axis']['mean_shift']
        results[skill]=dict(summary=out,pair_scores=examples,extra_step=delta,peak24=delta['24']>max(0,delta['23'],delta['25']),
                      axis_exceeds_controls=metric>max(0,out[result_key+'-control']['mean_shift'],out[result_key+'-reverse']['mean_shift']))
    return results
def generate():
    r={k:stats(k)for k in ['prior','new','lag','format']}
    save(OUT/'effects.json',r)
    for key,z in r.items():
        for kind,o in z.items():
            print(key,kind,[(t,round(o['summary'][t]['mean_shift'],3))for t in ('all16','all24','all32','all39','mixer24','input24','shared24','ffn24','shared-axis','input-axis')],o['peak24'])
if __name__=='__main__':generate()
