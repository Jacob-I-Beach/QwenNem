"""Post-hoc content diagnostics and top-token summary."""
from paths18 import *
import jobs18,compare18,collections
def prefix(t,x):
    text=x['text'].strip()
    if text.startswith(chr(96)*3)and '\n'in text:text=text.split('\n',1)[1].strip()
    row=text.splitlines()[0]if text else''
    if t['fmt']=='json':
        try:return json.JSONDecoder().raw_decode(text)[0]==t['target']
        except ValueError:return False
    return jobs18.grade(t,dict(stop='stop',text=row))
def diagnosis():
    keys={x['id']:x for x in jobs18.items()};grid={};table={};items={}
    for key in jobs18.test_order():
        if not (OUT/('work-'+key+'.json')).exists():continue
        stats,d=compare18.details(key);rows={};n=0;early=0;miss=0
        for k,rr in d.items():
            row=[]
            for x in rr:
                ok=prefix(keys[k],x)
                row.append(dict(prefix=ok,ok=x['ok'],natural=x['stop']=='stop',chars=len(x['text'])))
                assert not x['ok']or ok
                n+=int(ok);early+=int(ok and x['stop']=='length');miss+=int(ok and x['stop']=='stop'and not x['ok'])
                items.setdefault(k,collections.Counter()).update(dict(n=1,valid=x['ok'],prefix=ok,capped=x['stop']=='length'))
            rows[k]=row
        table[key]=dict(matched_start=n,extra_on_stopped=miss,at_cutoff=early,complete=stats['left']+stats['right'])
        grid[key]=rows
    return dict(rule='Exploratory first line or leading JSON only, disregarding the rest, fences, and stop status. This can count contradicted answers and miss late correct conclusions. It is neither the primary grade nor a verified factual score.',totals=table,items=items,records=grid)
def mechanics():
    data={}
    for tag in ('cal','rep','cal4','rep4'):
        rows=[]
        for v in read(OUT/(tag+'.json'))['data']:
            swaps=[u for u in v['rows']if u['rank']!=8]
            changes=sum(b['result']['top']!=v['base']['top']for b in swaps)
            rows.append(dict(id=v['id'],gap=v['base']['lead'],within_one=v['base']['lead']<=1,changed=changes,
                right=v['base']['margin']>0,top_correct=v['base']['top']==v['labels'][0],top_is_option=v['base']['top']in v['labels'], 
                option_flips=sum((b['result']['margin']>0)!=(v['base']['margin']>0)for b in swaps)))
        data[tag]=dict(rows=rows)
        for near in (True,False):
            r=[q for q in rows if q['within_one']==near]
            data[tag]['near'if near else'far']=dict(n=len(r),any_flip=sum(x['changed']>0 for x in r),flips=sum(x['changed']for x in r),wrong_pair=sum(not x['right']for x in r),top_unrelated=sum(not x['top_is_option']for x in r))
    return data
if __name__=='__main__':
    save(OUT/'sensitivity-by-prompt.json',mechanics())
    a=diagnosis();print(a['totals'])
    if len(a['totals'])==10:save(OUT/'visible-start.json',a)
