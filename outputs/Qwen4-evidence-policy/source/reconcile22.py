"""Reconcile an terminal observation race after the original checker rejected a missing client usage envelope."""
from base22 import *
import service19,analysis19,design22
def reconcile(i):
    cfg=design22.verify()
    folder=W/'campaign'/f'adaptive{i}'
    expected=OUT/f'worker-{i}.json'
    assert not expected.exists()
    tags=[str(91+i)+x for x in ('DH'if i%2 else'HD')]+cfg['schedule'][i]
    bundle=service19.inspect(folder)
    rows={};exceptions=[];j=0
    for t in tags:
        v=analysis19.scrub(read(R/(t+'.json')))
        assert v['live']and v['ticket']==t and not v['errors']and not v['game']
        event,=v['events']
        assert event['engine_events']==len(event['calls'])>0
        for n,call in enumerate(event['calls']):
            assert call['engine']==bundle['usage'][j];j+=1
            if call['usage']:
                assert all(call['engine'][field]==call['usage'][field] for field in ('prompt_tokens','completion_tokens'))
                continue
            assert n+1==len(event['calls']) and call['start_s']<event['wall_s']<=call['end_s']
            assert event['stop']=='deadline' or (event['stop']=='permission' and event['channel']['permissions'] and call['phase']=='auxiliary')
            assert call['engine']['finish']in ('cut','tool_calls','stop','length')
            exceptions.append(dict(tag=t,terminal=call['engine']['finish'],call=n+1,client_stop=event['stop'],wall_s=event['wall_s'],last_call_s=call['end_s'],server_tokens=call['engine']['completion_tokens']))
        rows[t]=v
    assert j==len(bundle['records'])==len(bundle['usage'])
    proof=W/('checkpoint-'+str(i));proof.mkdir()
    for k in ('before','restored'):shutil.copyfile(folder.parent/(k+'.json'),proof/(k+'.json'))
    bundle.update(tags=tags,data=rows)
    save(OUT/f'boundary-{i}.json',dict(at=now(),checked=j,overlap=exceptions,worker=i,reader=sha(H/'reconcile22.py'),
        rule='Keep every attempt and all engine costs. Report the last request even when the app terminated before receiving its usage envelope. Missing client envelope accepted only at a logged permission stop during an auxiliary call or observed deadline, last call crossing recorded stop, with positionally identical server ledger and complete placement telemetry. Never score that session as delivered. No retry or changed budget.'))
    save(expected,bundle)
    print('Reconciled',j,exceptions)
if __name__=='__main__':reconcile(int(sys.argv[1]))
