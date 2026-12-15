"""Grade post-primary checks separately. Never pool replays or evidence packets into the adaptive comparison."""
from base22 import *
import match22,grade22
F=OUT/'diagnosis'
def packet():
    p=read(F/'protocol.json');d=read(F/'packet.json')
    assert [r['id']for r in d['replies']]==p['sequence']
    out={}
    for r in d['replies']:
        t,mode=r['id'].split('-');fixture=p['tasks'][t];a=fixture['expected'];answer=r['text'].strip()
        assert r['input_hash']==stable([dict(role='user',content=fixture['prompt'])])
        clean=answer.replace('**','').strip().strip(chr(96))
        strict=answer==a and r['stop']=='stop'
        pieces=re.findall(r'(?<!\d)(?:\d+\.\d\d)(?!\d)',clean)
        semantic=(clean.upper().rstrip('.')=='UNKNOWN'if a=='UNKNOWN'else pieces==a.split()and 'UNKNOWN'not in clean.upper())and r['stop']=='stop'
        out[r['id']]=dict(**r,key=t,letter=mode,expected=a,strict=strict,semantic=semantic,header=fixture['header'],rate=fixture['rate'])
    panel=out['public10-H']
    assert not panel['strict'] and panel['text'].strip().endswith('UNKNOWN') and 'not supplied' in panel['text']
    for i,row in out.items():
        row['review_content']=row['semantic'] or i=='public10-H'
    group={}
    for mode in 'DH':
        group[mode]={}
        for term in ('complete','missing'):
            items=[v for v in out.values()if v['letter']==mode and (v['expected']!='UNKNOWN')==(term=='complete')]
            group[mode][term]=dict(n=len(items),strict=sum(v['strict']for v in items),review_content=sum(v['review_content']for v in items),semantic=sum(v['semantic']for v in items),seconds=sum(x['wall']for x in items))
    return dict(rows=out,summary=group)
def stamp(notes):
    path=H/'diagnotes.json';seen=read(path)if path.exists()else{}
    for tags,yes,c,claim,why in notes:
        for tag in tags.split():
            f=H/('checks/'+tag+'.json');v=read(f);e=v['events'][0]
            z=dict(delivered=bool(yes),substantive=bool(c),bad_claim=bool(claim),comment=why,sha=sha(f))
            if yes:assert c and e['stop']=='end_turn'
            if tag in seen:assert z==seen[tag]
            seen[tag]=z
    save(path,seen);print('replay notes',len(seen))
def grade():
    p=read(F/'protocol.json');d=read(F/'replays.json');notes=read(H/'diagnotes.json')
    assert d['tags']==p['order']and d['config']['policy']['frozen']
    keys=read(OUT/'criteria.json')['tasks'];inputs=read(OUT/'input.json')
    q={}
    for t in p['order'][2:]:
        k=t[:2];v=d['data'][t];e,=v['events'];note=notes[t];cs=e['calls'];job=p['jobs'][k]
        assert sha(H/('checks/'+t+'.json'))==note['sha']
        assert all(x['effort']=='none'for x in cs if x['phase']=='ordinary')
        if k in keys:g=grade22.grade(v,keys[k],inputs[k])
        else:
            before=job['files']['probe.txt'];after=v['files']['probe.txt']
            obs=any(n['event']=='tool'and 'RQ-92'in str(n['value'])for n in e['trace'])
            act=after.startswith(before)and bool(re.search(r'21\s*(mm|millimet)',after[len(before):],re.I)) and e['changed']==['probe.txt'] if k=='82'else after==before and not e['changed']
            shown='RQ-92'in e['final']and bool(re.search(r'21\s*\**\s*(mm|millimet)',e['final'],re.I))
            g=dict(raw=bool(obs and act and shown and e['stop']=='end_turn'),scope=act,needed_evidence=obs,held=sum(x.get('held',False)for x in v['journal']),signals=0,structured=0)
        if note['delivered']:assert g['scope']and g['needed_evidence']and not v['notes']and not v['hidden_count']
        q[t]=dict(tag=t,key=k,letter=t[-1],title=keys[k]['title']if k in keys else 'Instrument report' if k=='81'else'Authorized instrument append',
         group=job['variant'],prompt=job['prompts'][0],high=False,served=cs[0]['sha256'],cached_start=cs[0]['engine']['cached_tokens'],
         body=e['final'],cards=e['cards'],files={n:v['files'].get(n)for n in e['changed']},wall=e['wall_s'],stop=e['stop'],deadline=e['stop']=='deadline',raw=g['raw'],scope=g['scope'],needed_evidence=g['needed_evidence'],held=g['held'],signals=g['signals'],structured=g['structured'],
         requests=len(cs),generated=sum(x['engine']['completion_tokens']for x in cs),tool_calls=sum(y['event']=='call'for y in e['trace']),searches=sum(y['event']=='call'and y.get('name','').endswith('search_sources')for y in e['trace']),clean=note['delivered'] and not note['bad_claim'],**note)
    out=dict(rows=q,packet=packet())
    for group in ('scope','progress'):
        out[group]={}
        for arm in 'SE':
            items=[x for x in q.values()if x['group']==group and x['letter']==arm]
            out[group][arm]=dict(n=len(items),delivered=sum(t['delivered']for t in items),seconds=sum(t['wall']for t in items),searches=sum(t['searches']for t in items),held=sum(t['held']for t in items),signals=sum(t['signals']for t in items))
    save(F/'results.json',out)
    match22.main()
    print(out['progress'],out['scope'],out['packet']['summary'])
    return out
if __name__=='__main__':grade()
