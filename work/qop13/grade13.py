"""Offline checks. Active model calls are made only by test13 / the lab drivers."""
from paths13 import *
import statistics,collections
ANCHORS=['EMBER-714','TULIP-528','KITE-963']
def ordered(answer,keys):
    loc=[answer.upper().find(key)for key in keys]
    return min(loc)>=0 and loc==sorted(loc)
def correct(r):
    tag=r['tag'];s=r['answer'].upper()
    if tag=='primer':return None
    if tag.startswith('cold'):return ordered(s,ANCHORS)
    if tag.startswith('warm'):return 'TULIP-528'in s and 'LINDEN RIDGE'in s
    if tag=='extension':return ordered(s,['EMBER-714','SABLE-486','KITE-963'])and 'TULIP-528'not in s
    if tag=='recall-after-switch':return 'H44'in s and 'TULIP-528'in s
    if tag.startswith('gen'):return bool(s.strip()) and ', '.join(map(str,range(1,501))).startswith(s.lstrip())
    if tag.startswith('verify'):return '2205'in s.replace(',','')and 'Hawthorn Pier'.upper()in s
    if tag.startswith('context'):return 'STARLING-308'in s and 'RIDGE-419'in s and 'MEADOW-716'in s
    if tag.startswith('audit'):return '305'in s and 'MEADOW-716'in s
    return None
def records(root,folder):
    p=root/folder
    cfg=read(p/'config.json')
    rows=sorted([read(q)for q in p.glob('*.json')if not q.name.endswith(('-samples.json','.trace.json'))and q.name not in ('config.json','usage.json','mcp.json','phases.json')and 'payload'in read(q)],key=lambda r:r['index'])
    for x in rows:
        assert x['reply_sha']==digest(x['answer'].encode())
        samples=read(p/(x['tag']+'-samples.json'))
        x['telemetry_hash']=digest(enc(samples))
    ledger=[{k:y[k]for k in ('prompt_tokens','cached_tokens','completion_tokens','prefill_ms','decode_ms','finish')} for l in (p/'usage.json').read_bytes().splitlines()if l.strip()for y in [json.loads(l)]]
    ph=read(p/'phases.json')
    return dict(config=cfg,rows=rows,events=ph,ledger=ledger)
def receipt(group):
    d=H/'measured'/group
    p={k:read(d/(k+'.json'))for k in ('before','restored')}
    p['conditions']={f.name:records(d,f.name)for f in d.iterdir()if f.is_dir()and (f/'config.json').exists()}
    return p
def assess(batch):
    results=[]
    assert batch['before']['state']['ctx']==batch['restored']['state']['ctx']==135168 and not batch['restored']['state']['unloaded']
    for key,arm in batch['conditions'].items():
        cfg=arm['config'];rows=arm['rows'];events=arm['events'];ix=1 if events else 0
        if events:
            assert events[0]['event']=='setup'
        assert len(rows)==len(arm['ledger'])and cfg['ctx']==135168 and cfg['kv']=='q8' and cfg['mtp']==1 and cfg['threads']==8
        for r,l in zip(rows,arm['ledger'],strict=True):
            assert r['arm']==key and r['model']==cfg['engine'] and r['reply_sha']==digest(r['answer'].encode())
            assert (l['prompt_tokens'],l['completion_tokens'],l['cached_tokens'])==(r['prompt_tokens'],r['output_count'],r['cache'])
            assert r['input_count']+r['cache']==r['prompt_tokens']
            assert (r['cache']==0)==r['reset']
            if r['tag'].startswith(('cold','warm')):
                n=int(r['tag'][4:].split('-')[0])
                if r['reset']:assert r['input_count']==n
                else:assert r['cache']>=n-8
            v=dict(mode=key,tag=r['tag'],n=r['input_count'],cached=r['cache'],pass_check=correct(r),first=r['first_text'],wall=r['wall'],prefill=r['prefill_s'],
                   read_rate=r['input_rate'],out_n=r['output_count'],decode=r['decode_s'],rate=r['output_rate'],gpu_hits=r['expert_resident_pct'],reply_digest=r['reply_sha'],request_digest=r['payload'],
                   cap=r['stop']=='length',slots_initial=cfg['slots'],reading_slots=cfg['slots'],answer_slots=cfg['slots'],switch_ms=0.0,freed_mib=0,
                   outcome='static',drafts=r['drafts'])
            if events:
                e=events[ix];ix+=1
                v['retried']=e['event']=='retry'
                if v['retried']:
                    v['retry_ms']=e['elapsed_ms']
                    e=events[ix];ix+=1
                assert e['new']==r['input_count'] and e['reused']==r['cache'],(key,r['tag'],e,r['input_count'],r['cache'])
                if e['event']=='keep':
                    assert e['new']<events[0]['threshold']
                    v.update(outcome='no switch',reading_slots=e['slots'],answer_slots=e['slots'])
                elif e['event']=='skip':
                    assert e.get('reason')in ('pressure','postcheck')
                    v.update(outcome='simulated pressure fallback' if key=='recover' else 'fallback',answer_slots=None,reading_slots=None)
                else:
                    x=events[ix];ix+=1
                    assert e['event']=='in'and x['event']=='out'and x['chunk']==e['old']==events[0]['small']and x['old']==e['chunk']==4096
                    assert e['new']>=events[0]['threshold'] and e['old'] in (512,2048)
                    assert e['slots']==x['slots0']and e['bytes']==x['bytes0'] and x['pos']==r['prompt_tokens']
                    assert x['scratch0']==e['scratch']and x['scratch']==e['scratch0']
                    delta=(x['scratch0']-x['scratch'])/2**20
                    v.update(outcome='switched',entry_slots=e['slots0'],reading_slots=e['slots'],answer_slots=x['slots'],
                        added_slots=x['slots']-e['slots'],switch_ms=round(e['total_ms']+x['total_ms'],4),freed_mib=delta,
                        to_pool_mib=(x['bytes']-e['bytes'])/2**20,free_after_mib=x['free']/2**20)
            results.append(v)
        assert len(events)==ix,(len(events),ix)
    return results
def per_mode(observations):
    q=[r for r in observations if r['tag'].startswith('cold32768')]
    med=lambda k:statistics.median(r[k]for r in q)
    t=[r for r in observations if r['outcome']=='switched']
    checks=[v for v in observations if v['pass_check']is not None]
    return dict(median_first=med('first'),median_wall=med('wall'),median_read=med('read_rate'),median_write=med('rate'),npass=sum(x['pass_check']for x in checks),n=len(checks),
         score_s=med('prefill')+1024/med('rate'),min_recovered=min((z['added_slots'] for z in t),default=None),
         median_switch_ms=statistics.median(z['switch_ms'] for z in t)if t else None,
         median_hit_pct=med('gpu_hits'),median_slots=med('answer_slots'))
def screen(data):
    rows=assess(data)
    for tag in ('primer','cold4096-1','warm4096-1'):
        z=[x for x in rows if x['tag']==tag and x['mode'].startswith('control-')]
        assert len(z)==3 and len(set(x['reply_digest']for x in z))==len(set(x['request_digest']for x in z))==1
    table={m:per_mode([x for x in rows if x['mode']==m])for m in ['static2','static4','dynamic','compact']}
    viable=[m for m in ['dynamic','compact']if table[m]['npass']==table[m]['n']and table[m]['min_recovered']>=250 and sum(x['outcome']=='switched' and x['mode']==m for x in rows)==5]
    return dict(table=table,selected=min(viable,key=lambda m:table[m]['score_s'])if viable else None)
def save_screen():
    pilot=receipt('pilot');s=receipt('screen')
    results=screen(s)
    save(OUT/'pilot.json',pilot);save(OUT/'screen.json',s);save(OUT/'screen-results.json',results)
    print(results)
if __name__=='__main__':save_screen()
