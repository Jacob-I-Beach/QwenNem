"""Offline audit of the v1 Qwen'Nem records. Python standard library only. Never loads a model."""
from pathlib import Path
import collections,hashlib,json,sys,re,math
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def close(x,y):return abs(x-y)<1e-5
def audit(root):
    assert __debug__,'Use ordinary Python without optimization.'
    def read(p):return json.loads((root/p).read_bytes())
    def parse(p):return [json.loads(x)for x in(root/p).read_bytes().splitlines()if x.strip()]
    def results(k):return read('baseline/'+k+'.json')
    suite=read('suite-v1/protocol.json')
    inputs=read('suite-v1/inputs.json');keys=read('suite-v1/keys.json')
    for k,s in suite['frozen'].items():assert sha((root/'suite-v1'/(k+'.json')).read_bytes())==s
    assert sha((root/'suite-v1/protocol.json').read_bytes())==results('integrity')['protocol']
    assert results('integrity')['reserve_hash_checked']and all(results('integrity')['negative_and_positive'].values())
    assert all(z['valid']['passed']and not z['broken']['passed']for z in results('integrity')['saved_code'].values())
    assert set(inputs['projects'])==set(keys['projects'])==set(suite['order'])and len(suite['order'])==48
    assert set(inputs['capability'])==set(keys['capability'])and len(inputs['capability'])==32
    assert len({k[:2]for k in suite['order'][:24]})==len({k[:2]for k in suite['order'][24:]})==24
    assert results('release-check')['equal']
    for a,b in zip(*(x['replies']for x in results('release-check')['cases']),strict=True):
        assert all(a[k]==b[k] for k in ('request','text','stop','input','output'))
    def settings(d):
        cfg=d['config']
        assert cfg['slots']==963 and cfg['cache_ram']==4096 and cfg['ctx']==135168 and cfg['policy']['frozen']
        assert cfg['engine']==results('integrity')['engine']
        assert len(d['records'])==len(d['usage'])
        for r in d['records']:
            for t in ('before','prefilled','after'):
                assert r[t]['hash']==d['records'][0]['before']['hash']
                assert r[t]['mask']==d['records'][0]['before']['mask']
                assert int(r[t]['mask'],16).bit_count()==963
    d=results('capability');settings(d);c=results('capability-grades')
    for item,r,receipt in zip(suite['series'],d['replies'][1:],d['usage'][1:],strict=True):
        k=item['id'];m=item['mode'];g=c['cases'][k+'-'+m]
        assert g['input_hash']==sha(enc(inputs['capability'][k]))
        assert g['reply_hash']==sha(r['text'].encode())and r['text']==g['text']
        assert (receipt['prompt_tokens'],receipt['completion_tokens'],receipt['cached_tokens'])==(r['input'],r['output'],r['cached'])
        assert g['delivery']==(g['indicator']and g['contract']and r['stop']=='stop')
    for m,row in c['summary'].items():
        z=[x for x in c['cases'].values()if x['mode']==m]
        assert len(z)==32
        for name in ('wall','output','delivery','replay','content','conflict','reliable'):
            assert close(sum(v[name]for v in z),row[name])
    arc=results('archive');settings(arc);sequence=results('archive-grades')
    assert len(arc['usage'])==3 and arc['usage'][0]['prompt_tokens']==131072 and not arc['usage'][0]['cached_tokens']
    for r,m,q,grade in zip(arc['replies'],arc['usage'],read('suite-v1/long.json')['questions'],sequence['rows'],strict=True):
        assert r['cached']==m['cached_tokens']and r['id']==q[0]
        assert grade['passed']==(r['text'].strip()==q[2]and r['stop']=='stop')
    assert sequence['delivery']==all(r['passed']for r in sequence['rows'])
    totals=[];machines=results('machine');final=results('reviewed');votes=results('review')
    for i in range(2):
        w=results('agent-'+str(i));settings(w);j=0
        assert w['tags']==suite['order'][24*i:24*(i+1)]
        for k in w['tags']:
            t=w['events'][k];r=machines['cases'][k];f=final['cases'][k]
            assert t['ticket']==k and t['live'] and not t['errors']and not t['game']
            assert t['initial']=={p:sha(data.encode())for p,data in inputs['projects'][k]['files'].items()}
            assert r['answers']==[z['final']for z in t['events']]
            assert close(r['wall'],sum(z['wall_s']for z in t['events']))
            assert r['machine_pass']==all(r[a]for a in ['content','format_ok','scope','artifact','handoff','verification','evidence'])
            assert votes[k]['sha']==sha(enc(r)) and votes[k]['accept']==f['accepted'] and not votes[k]['human_vote']
            assert votes[k]['text_digest']==sha(enc(r['answers']))
            if f['accepted']:assert r['scope']and r['artifact']and r['handoff']
            assert r['offset']==j
            for event in t['events']:
                assert len(event['calls'])==event['engine_events']
                for c0 in event['calls']:
                    assert w['usage'][j]==c0['engine'];j+=1
                    if c0['phase']=='ordinary':assert c0['effort']=='xhigh'
            if keys['projects'][k]['key']['code']:
                check=results('behavior-checks')[k]
                if check.get('passed'):
                    name=next(iter(keys['projects'][k]['key']['writes']))
                    assert sha(t['files'][name].encode())==check['sha'] and all(test['passed']for test in check['cases'])
        assert len(w['usage'])==j;totals.append(j)
    for prog,score in [(machines,'machine_pass'),(final,'accepted')]:
        r=prog['cases'];s=prog['summary']
        assert len(r)==48 and s['success']==sum(v[score]for v in r.values())
        assert s['both']==sum(r[f'{i:02d}X'][score]and r[f'{i:02d}Y'][score]for i in range(1,25))
        assert close(s['wall'],sum(v['wall']for v in r.values()))
        assert s['model_calls']==sum(totals)and s['tool_count']==sum(len(v['tools'])for v in r.values())
    m=read('teaching-v1/manifest.json')
    # Repository edition. The original row sources remain private. Check published catalog
    # metadata and references, without claiming a content audit of the missing history.
    for p,val in m['files'].items():
        if p!='history.jsonl':assert sha((root/'teaching-v1'/p).read_bytes())==val,p
    b=parse('teaching-v1/catalog.jsonl')
    catalog={v['record_id']:v['row_sha256']for v in b}
    assert len(catalog)==len(b)==m['historical']['source_rows']
    assert all(not v['eligible'] and re.fullmatch(r'[0-9a-f]{64}',v['row_sha256'])for v in b)
    labels=parse('teaching-v1/decisions.jsonl');ex=parse('teaching-v1/proposals.jsonl')
    assert len({v['id']for v in labels})==len(labels)==m['labels']
    held={v['family']for v in labels if v['split']=='review-only'}
    assert {v['id']for v in labels if v['split']=='development'}=={v['id']for v in ex}
    assert not {v['family']for v in ex}&held
    for v in labels:
        assert catalog[v['record_id']]==v['source']['row_sha256']
        if v['split']=='development':
            o=next(x for x in ex if v['id']==x['id'])
            assert json.loads(o['messages'][1]['content'])==v['input']and json.loads(o['messages'][2]['content'])==v['target']
    assert not read('teaching-v1/families.json')['warnings']
    assert not read('teaching-v1/overlap.json')['flags']
    assert all(x['negative_rejected']and x['matched']for x in read('teaching-v1/validation.json'))
    return dict(tier1=64,long_turns=3,desktop_projects=48,agent_model_calls=sum(totals),catalog_entries=len(b),history_verified=False,
        teacher_labels=len(labels),dev=len(ex),held=len(labels)-len(ex),human_votes=m['human_votes'])
if __name__=='__main__':print(audit(Path(__file__).resolve().parent))
