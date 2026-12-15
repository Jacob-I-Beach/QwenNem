"""Offline standard-library verifier. Never starts a model. Python 3.11+."""
from pathlib import Path
import json,hashlib,math,collections,sys,re
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def close(a,b):return abs(a-b)<1e-7
def check(root):
    assert __debug__
    def j(k):return json.loads((root/(k+'.json')).read_bytes())
    a=j('daily-results');plan=j('daily-plan');raw=j('native-records')
    assert len(raw)==len(a['cases'])==32
    seen=collections.defaultdict(list);requests=0
    for tag in plan['launch']:
        m=j('agent-'+tag)
        assert m['config']['slots']==963 and m['config']['cache_ram']==4096 and m['config']['engine']==plan['engine']
        assert m['config']['flags_checked']['--cache-ram']=='4096'
        assert m['config']['policy']['reset']==(tag[0]in 'CD')
        assert (m['config']['policy']['profile']=='numerical')==(tag[0]in 'BD')
        ids=plan['order']if tag.endswith('f')else plan['order'][::-1]
        assert m['tags']==[k+tag for k in ids]
        i=0
        for id in m['tags']:
            v=raw[id];x=a['cases'][id];calls=[c for t in v['events']for c in t['calls']]
            first=m['records'][i];assert first['logits']['digest']==x['first_logit']and first['before']['hash']==x['first_memory']
            assert calls[0]['sha256']==x['cur_prompt']and calls[0]['engine']['cached_tokens']==x['first_cached']
            assert [t['final']for t in v['events']]==x['answers']
            assert [t['name']for e in v['events']for t in e['trace']if t['event']=='call']==x['actions']
            assert close(sum(t['wall_s']for t in v['events']),x['wall'])
            assert x['ok']==all(x[k]for k in ['timely','scope','core','form','support'])
            assert x['strict']==(x['ok'] and not any('gloss'in b.lower() for b in x['options']))
            for n,y in enumerate(calls):
                assert y['engine']==m['usage'][i]
                if y['phase']=='ordinary':assert y['effort']=='xhigh'
                r=m['records'][i];i+=1
                if r['reset']['reset']:
                    assert r['before']['hash']==m['records'][0]['before']['hash']
                    assert r['before']['mask']==m['records'][0]['before']['mask']
                assert r['reset']['reset']==(n==0 and tag[0]in 'CD')
                assert all(int(r[x]['mask'],16).bit_count()==963 for x in ('before','prefilled','after'))
            seen[tag[0]].append(x)
        assert i==len(m['usage'])==len(m['records']);requests+=i
    for key,vs in seen.items():
        v=a['summary'][key];assert len(vs)==8
        for field in ['ok','strict','wall','notes','tools','calls','restored','restore_bytes','restore_ms','swaps']:
            assert close(v[field],sum(x[field]for x in vs))
        for k,item in [('first_logit','logits'),('top','top'),('actions','actions'),('first_memory','members')]:
            assert v['repeat'][item]==sum(a['cases'][x+key+'f'][k]==a['cases'][x+key+'r'][k]for x in plan['order'])
    study=j('weights-plan');train=j('development');transfer=j('locked-transfer')
    assert study['data']==sha(enc(train)) and study['transfer_inputs']==sha(enc(transfer))
    assert not {x['kind']for x in train['train']+train['development']}.intersection(x['kind']for x in transfer)
    fits=j('fits');score=j('development-scores')
    assert score['noop']['outputs']==score['original']['outputs']and len(train['train'])==64
    for tag,v in fits['fits'].items():
        d=root/'variants'/tag
        b=(d/'expert.q8').read_bytes()
        assert len(b)==1114112 and sha(b)==v['export']['digest']
        assert sha((d/'binding.json').read_bytes())==v['export']['manifest']
        original=v['export']['tensors']['39']['base_sha']
        assert (sha(b)==original)==(tag=='noop')
    assert len({v['export']['tensors']['39']['base_sha']for v in fits['fits'].values()})==1
    plan=j('release-plan');metrics=j('weight-results')
    results={};requests_seen=collections.defaultdict(set)
    for name in plan['order']:
        d=j('trial-'+name);cfg=d['config'];tot=collections.defaultdict(list)
        assert cfg['slots']==963 and cfg['cache_ram']==4096 and cfg['engine']==plan['runtime']
        assert cfg['overlay']==(None if name=='Foriginal'else fits['fits'][name[1:]]['export']['manifest'])
        order=transfer[::-1]if name[0]=='A'else transfer
        sig=[]
        for case,row,u,r in zip(order,d['rows'][1:],d['usage'][1:],d['records'][1:],strict=True):
            assert case['id']==row['id']
            prompt=dict(model='qwen4-local',messages=case['messages'],temperature=0,seed=84751,max_tokens=48,stream=False,reasoning_effort='none',chat_template_kwargs={'enable_thinking':False})
            assert sha(enc(prompt))==row['request']
            requests_seen[case['id']].add(row['request'])
            assert row['sha']==sha(row['text'].encode())and row['n']==u['prompt_tokens']and row['output']==u['completion_tokens']
            if name[0]in 'RF':assert r['before']['hash']==d['records'][0]['before']['hash']
            if name[0]=='F':assert r['before']['hash']==r['after']['hash']==r['prefilled']['hash']
            assert r['reset']['reset']==(name[0]=='R')
            val=row['text'].strip().strip(' *.\r\n\t'+chr(96))
            right=row['stop']=='stop'and val==case['labels'][0]
            tot[case['split']].append((right,case['pair'],row['wall']))
            sig.append((row['sha'],r['logits']['digest'],row['stop']))
        results[name]=sig
        for split,ls in tot.items():
            t=metrics['summary'][name][split];groups=collections.defaultdict(list)
            for ok,group,_ in ls:groups[group].append(ok)
            assert t['right']==sum(q[0]for q in ls)
            assert t['pairs']==sum(len(l)==2 and all(l)for l in groups.values())
            assert close(t['seconds'],sum(q[2]for q in ls))
    assert len(requests_seen)==64 and all(len(x)==1 for x in requests_seen.values())
    assert results['Fnoop']==results['Foriginal']
    fitted=j('fitcheck')
    assert fitted['noop']['rows']==j('train-capture')['scores']
    for tag,v in fitted.items():
        assert [x['id']for x in v['rows']]==[y['id']for y in train['train']]
        assert sum(a['best']==a['labels'][0]for a in v['rows'])==v['score']['top']
        assert sum(a['best']in a['labels']for a in v['rows'])==v['score']['opening']
        assert sum(a['scores'][a['ids'].index(a['labels'][0])]>a['scores'][a['ids'].index(a['labels'][1])]for a in v['rows'])==v['score']['ranked']
    app=j('application-attempts');summary=j('application-summary')
    for tag in ['J','K']:
        engine=j('application-'+tag);ii=0
        for ticket in engine['tags']:
            event=app[ticket]['events'][0]
            assert event['final']==summary[ticket]['answer']and event['stop']==summary[ticket]['stop']
            assert event['calls'][0]['sha256']==summary[ticket[:2]+'J']['first']
            for call in event['calls']:
                assert call['engine']==engine['usage'][ii]
                assert engine['records'][ii]['before']['hash']==engine['records'][0]['before']['hash']
                ii+=1
        assert ii==len(engine['usage'])==len(engine['records'])
    return dict(sessions=len(raw),requests=requests,policies=len(seen),train=len(train['train']),development=len(train['development']),overlays=len(fits['fits']),comparisons=len(results),transfer_responses=sum(len(x)for x in results.values()),identity_replies=len(results['Fnoop']))
if __name__=='__main__':print(check(Path(__file__).resolve().parent))
