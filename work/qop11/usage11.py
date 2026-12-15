from base11 import *
from collections import Counter
def collect(phase):
    plan=read(OUT/'protocol.json');a=read(OUT/'sessions.json');repeat=read(OUT/'repeat.json')['receipt']
    seq=plan['order'][:]
    def entries(r,stage):
        for t in r['events']:
            for call in t['calls']:
                yield dict(group=stage,tag=r['ticket'],engine=call['engine'])
    for k in seq:
        yield from entries(a[k],'prior' if k.startswith('10')else'primary')
        if k=='05C':yield from entries(repeat,'path_repeat')
    if phase=='main':return
    for r in read(OUT/'reader-results.json'):
        yield dict(group='readings',tag=r['tag'],used=r['call']['usage'])
    for name,protocol in [('transfer','transfer-protocol.json'),('student','student-design.json')]:
        trials=read(OUT/(name+'-results.json'))
        for k in read(OUT/protocol)['order']:
            r=trials[k]
            if k=='13P':yield dict(group='interrupted_reading',tag=k,engine=read(OUT/'incomplete-reader.json')['engine'])
            if r['opinion']:yield dict(group=name+'_opinion',tag=k,used=r['opinion']['call']['usage'])
            yield from entries(r['session'],name)
    if phase=='before_hold':return
    hold=read(OUT/'hold-results.json')
    for key in read(OUT/'hold-protocol.json')['order']:
        item=hold[key]
        if item['opinion']:yield dict(group='hold_opinion',tag=key,used=item['opinion']['call']['usage'])
        yield from entries(item['session'],'hold')
def confirm(records,events):
    assert len(records)==len(events)
    for rec,line in zip(records,events,strict=True):
        if 'engine'in rec:assert rec['engine']==line,rec['tag']
        else:assert all(rec['used'][k]==line[k]for k in ('prompt_tokens','completion_tokens')),rec['tag']
    return dict(n=len(records),order=digest(enc(records)),engine=digest(enc(events)),groups=dict(Counter(z['group']for z in records)),
       generated=sum(x['completion_tokens']for x in events),finish=dict(Counter(x['finish']for x in events)))
def run(phase='all'):
    records=list(collect(phase));first=records[0]['engine']['at'];cols=list(records[0]['engine'])
    with (APP/'state/usage.json').open('rb')as f:
        # Discard other ledger entries. No keys or personal input.
        lines=[{k:y[k] for k in cols}for line in f if line.strip()and (y:=json.loads(line))['at']>=first][:len(records)]
    audit=confirm(records,lines);print(audit)
    if phase=='all':
        save(OUT/'usage.json',dict(audit=audit,extra=[event for event,rec in zip(lines,records)if 'used'in rec],
             method='Native receipts match the local usage ledger on all recorded engine fields. Reading requests match input and generation counts. The ledger contains no prompt text. No usage from other work is included.'))
if __name__=='__main__':run('main'if '--primary'in sys.argv else'all')
