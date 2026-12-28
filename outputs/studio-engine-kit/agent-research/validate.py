"""Verify this study offline from its archived inputs. No package dependencies."""
import sys, json, re, math, hashlib
from pathlib import Path
from urllib.parse import urlparse
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
import replay
def fetch(name):
    return json.loads((p/(name+'.json')).read_bytes())
def main():
    if not __debug__:raise RuntimeError('Enable assertions')
    data=fetch('analysis')
    assert data==replay.run()
    assert len(data['scopes'])==28
    assert [data['scopes']['90-1-0']['scores'][k]for k in ('base','frozen','varied')]==[19,17,17]
    assert data['d3']['core']['any']==30 and data['d3']['passed']['any']==22
    assert data['d3']['passed']['all']==14
    assert data['d0']['packets']['core']['scores']==dict(A=19,B=22,C=18,D=24)
    assert data['d0']['packets']['on_time']['scores']==dict(A=14,B=18,C=13,D=16)
    assert data['roles']['base']['high']['given']['actions']==14
    assert data['roles']['base']['high']['given']['n']==8
    assert data['roles']['base']['high']['need']['correct_route']==12
    assert data['roles']['varied']['unchanged_actions']==48
    counts=[sum((s['scores']['base']==max(s['scores'].values())and list(s['scores'].values()).count(s['scores']['base'])==n)for s in data['scopes'].values())for n in (1,2,3)]
    assert counts==[25,2,0]
    reg=fetch('sources');sources=reg['sources'];ids={r['id'] for r in sources}
    assert len(ids)==len({r['url']for r in sources})==len(sources)==92
    repos=[r for r in sources if r['kind']=='Repository']
    assert len(repos)==53 and len({r['repository']for r in repos})==50
    assert sum(r['kind']=='First-party guide'for r in sources)==15
    assert sum(r['kind']=='Paper'for r in sources)==24
    for r in sources:
        assert r['group']in reg['areas'] and str(r['priority'])in reg['priorities']
        assert all(r[v].strip()for v in ('concept','risk','trial','title'))
        u=urlparse(r['url']);assert u.scheme=='https'and u.netloc
        if r['kind']=='Repository':
            assert u.netloc=='github.com' and re.fullmatch('[0-9a-f]{40}',r['blob'])
            if 'lines'in r:
                a,b=r['reviewed'];c,d=r['lines']
                assert a<=c<=d<=b
        if r['kind']=='Paper':
            assert u.netloc=='arxiv.org'and re.fullmatch(r'/abs/\d{4}\.\d{5}v\d+',u.path)
    cards=fetch('experiments')
    assert len(cards)==len({r['id']for r in cards})==14
    assert all(set(r['refs'])<=ids and r['group']in reg['areas']for r in cards)
    models=fetch('models');art=fetch('artifacts')
    assert len(models['candidates'])==6 and models['measured_here']is False
    for f in art.values():
        assert math.isclose(f['GiB'],f['bytes']/2**30,abs_tol=.00051)
        assert re.fullmatch('[0-9a-f]{64}',f['sha256']) and f['version']in f['link']
    assert art['control']['bytes']==art['paired']['bytes'] and art['control']['sha256']!=art['paired']['sha256']
    cfg=models['inkling_config'];loop=cfg['loop_config'];layers=list(range(cfg['num_hidden_layers']))+list(range(loop['core_start'],loop['core_end']))*(loop['num_passes']-1)
    assert len(layers)==48 and sum(i in cfg['local_layer_ids']for i in layers)==40
    width=4*cfg['head_dim']*cfg['num_key_value_heads']
    assert width==4*cfg['swa_head_dim']*cfg['swa_num_key_value_heads']==4096
    estimate=lambda n:width*(8*n+40*min(n,cfg['sliding_window_size']))/2**30
    assert [round(estimate(n),2)for n in [32768,65536,135168,262144,1048576]]==[1.16,2.16,4.28,8.16,32.16]
    h=(p/'index.html').read_text('utf8')
    embedded=json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>',h).group(1))
    assert embedded==dict(registry=reg,analysis=data,models=models,experiments=cards,files=art)
    assert not re.search(r'<script[^>]*\bsrc=|<iframe|\bfetch\(|XMLHttpRequest|localStorage',h)
    for f,v in fetch('checksums').items():
        item=(p/f).resolve()
        assert item.is_relative_to(p) and hashlib.sha256(item.read_bytes()).hexdigest()==v,f
    print('D3.5 research checks passed. 92 sources, 50 repositories, 14 experiments, six model candidates and 28 scoring policies across the recorded D3 jobs.')
if __name__=='__main__':main()
