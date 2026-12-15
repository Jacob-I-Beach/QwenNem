"""CPU scoring of frozen text outputs. Primary score is entire delivery, never first-word accuracy."""
from paths19 import *
import lessons19 as c,collections,statistics,math,csv,io
def normalize(t):return t.strip().strip(' *.\r\n\t'+chr(96))
def summarize(tag):
    p=read(OUT/'release-plan.json');codes=p['codes'];bank=read(OUT/'locked-transfer.json')
    z=read(OUT/('trial-'+tag+'.json'))
    order=bank[::-1]if tag.startswith('A')else bank
    assert z['config']['cache_ram']==4096 and z['config']['slots']==963 and z['config']['engine']==p['runtime']
    assert z['config']['variant']==tag
    tagset=('transfer','recode','retention')
    ds={k:{}for k in tagset}
    for x,v,meta,u in zip(order,z['rows'][1:],z['records'][1:],z['usage'][1:],strict=True):
        assert x['id']==v['id'] and v['sha']==digest(v['text'].encode())
        top=meta['logits']['top'];txt=normalize(v['text'])
        want=x['labels'][0]
        strict=v['stop']=='stop'and txt==want
        alt=v['stop']=='stop'and txt.casefold()==want.casefold()
        starts=bool(re.search('^'+re.escape(want)+r'(?![A-Za-z0-9])',txt,re.I))
        wrong=bool(re.search('^'+re.escape(x['labels'][1])+r'(?![A-Za-z0-9])',txt,re.I))
        ds[x['split']][x['id']]=dict(key=x['kind'],id=x['id'],pair=x['pair'],right=strict,casefolded=alt,
          top_code=top,logits=meta['logits']['digest'],exact_word=top==codes.get(want),allowed_word=top in codes.values(),
          start=starts,opposite=wrong,other=not(starts or wrong),finish=v['stop'],text=v['text'],expected=want,wall=v['wall'],n=v['n'],
          resident=meta['before']['hash'],after=meta['after']['hash'],request=v['request'],cached=u['cached_tokens'],output=v['output'],restore=meta['reset']['count'])
    return ds
def metrics(x):
    v=list(x.values());g=collections.defaultdict(list)
    for u in v:g[u['pair']].append(u)
    both=sum(len(l)==2 and all(y['right']for y in l)for l in g.values())
    double=sum(len(l)==2 and all(y['start']for y in l)for l in g.values())
    score={k:sum(y[k]for y in v)for k in ('right','start','opposite','other','casefolded','output','restore','cached','exact_word','allowed_word')}
    return dict(**score,n=len(v),natural=sum(y['finish']=='stop'for y in v),pairs=both,starts_both=double,seconds=sum(y['wall']for y in v),
      yes=sum(normalize(y['text']).lower()=='yes'for y in v),no=sum(normalize(y['text']).lower()=='no'for y in v),
      by_template={k:sum(y['right']for y in v if y['key']==k)for k in sorted({j['key']for j in v})})
def join(a,b):
    assert set(a)==set(b) and all(a[i]['request']==b[i]['request']for i in a)
    return dict(new=[i for i in a if b[i]['right']and not a[i]['right']],lost=[i for i in a if a[i]['right']and not b[i]['right']],
      changed=sum(a[i]['text']!=b[i]['text']for i in a),equal_first=sum(a[i]['logits']==b[i]['logits']for i in a),
      equal_slots=sum(a[i]['resident']==b[i]['resident']for i in a),
      start_improved=[i for i in a if b[i]['start']and not a[i]['start']],start_lost=[i for i in a if a[i]['start']and not b[i]['start']],
      delivery_from_correct_opening=[i for i in a if b[i]['right']and not a[i]['right']and a[i]['start']],
      verdict_repaired=[i for i in a if b[i]['right']and a[i]['opposite']])
def analyze():
    p=read(OUT/'release-plan.json')
    rows={tag:summarize(tag)for tag in p['order']}
    stats={tag:{k:metrics(r)for k,r in x.items()}for tag,x in rows.items()}
    pairs={}
    for a,b in [('Foriginal','Fnoop'),('Fnoop','Fopening'),('Fnoop','Ftruth'),('Fnoop','Fboth'),('Fnoop','Frandom'),('Fopening','Fboth'),('Rnoop','Rboth'),('Anoop','Aboth'),('Fnoop','Rnoop'),('Fboth','Rboth'),('Rnoop','Anoop'),('Rboth','Aboth')]:
        pairs[a+'-'+b]={k:join(v,rows[b][k])for k,v in rows[a].items()}
    assert all(x['changed']==0 for x in pairs['Foriginal-Fnoop'].values())
    checks={}
    for k in 'FRA':
        ref=stats[k+'noop'];t=stats[k+'both'];v=t['transfer'];z=ref['transfer']
        checks[k]=dict(delta=v['right']-z['right'],pair_gain=v['pairs']-z['pairs'],recode_loss=ref['recode']['right']-t['recode']['right'],
            retention_loss=ref['retention']['right']-t['retention']['right'],starts_gain=v['start']-z['start'])
    a=checks['F']
    qualified=(a['delta']>=3 and a['pair_gain']>=2 and a['recode_loss']<=1 and a['retention_loss']<=1 and stats['Fboth']['transfer']['right']>stats['Frandom']['transfer']['right'])
    inter={j:stats['Fboth']['transfer'][j]-stats['Ftruth']['transfer'][j]-stats['Fopening']['transfer'][j]+stats['Fnoop']['transfer'][j]for j in ['right','start','pairs','exact_word','allowed_word','seconds']}
    return dict(summary=stats,comparisons=pairs,gains=checks,qualified=qualified,interaction=inter)
def csv_data():
    fields=None;buf=io.StringIO(newline='')
    for tag in read(OUT/'release-plan.json')['order']:
        for k,z in summarize(tag).items():
            for v in z.values():
                record=dict(model=tag,split=k,**{s:t for s,t in v.items()if s!='text'})
                if fields is None:fields=list(record);w=csv.DictWriter(buf,fieldnames=fields);w.writeheader()
                w.writerow(record)
    return buf.getvalue().encode('utf-8-sig')
if __name__=='__main__':
    plan=read(OUT/'release-plan.json')
    for tag in plan['order']:
        if not (OUT/('trial-'+tag+'.json')).exists():continue
        v={k:metrics(q)for k,q in summarize(tag).items()}
        print(tag,[(m['right'],m['start'],m['pairs'],m['natural'],round(m['seconds'],2))for m in v.values()])
    if all((OUT/('trial-'+t+'.json')).exists()for t in plan['order']):
        d=analyze();print(d['gains'],d['qualified'])
        save(OUT/'weight-results.json',d);(OUT/'weight-trials.csv').write_bytes(csv_data())
