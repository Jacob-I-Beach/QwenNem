"""Public reference integration checks. Only fixed public terms and source URLs go online. No model calls."""
from base8 import *
import tempfile,shutil,sys,subprocess,os,sqlite3,json,contextlib
import online8,bank8
def call(service,profile,requests,active=True,offline=False):
    environment=dict(os.environ,QWEN_HOME=str(profile),QWEN_TURN_TRIAL='1'if active else'0',QWEN_RESEARCH_OFFLINE='1'if offline else'0')
    queries=[dict(jsonrpc='2.0',id=0,method='tools/list')]
    for ix,(name,kw) in enumerate(requests,1):
        queries.append(dict(jsonrpc='2.0',id=ix,method='tools/call',params=dict(name=name,arguments=kw)))
    p=subprocess.run([sys.executable,'-I','-B',str(service)],input=b''.join(enc(x)+b'\n'for x in queries),capture_output=True,timeout=75,env=environment,check=True)
    output=[json.loads(ln) for ln in p.stdout.splitlines() if ln.strip()]
    assert len(output)==len(queries)
    catalog=output[0]['result']['tools']
    assert {k['name']for k in catalog}=={'search_sources','read_source','workspace_inventory','verify_text_file','compute_check'}
    assert ('offline_only'in catalog[0]['inputSchema']['properties'])==active
    data=[]
    for r in output[1:]:
        if r['result']['isError']:raise RuntimeError(r['result']['content'][0]['text'])
        data.append(json.loads(r['result']['content'][0]['text']))
    return data
def software():
    with tempfile.TemporaryDirectory()as d:
        folder=Path(d);shutil.copyfile(H/'starting.sqlite3',folder/'public-references.sqlite3')
        class Service:
            def __init__(self):self.count=0
            def search(self,*a):
                self.count+=1
                if self.mode=='down':raise OSError('not connected')
                if self.mode=='warning':return dict(warnings=['index unavailable'],results=[],status='no_results')
                return dict(warnings=[],results=[],status='no_results')
            def read(self,url,focus):
                self.count+=1
                if self.mode=='down':raise OSError('not connected')
                if self.mode=='barrier':return dict(status='access_barrier',url=url)
                return dict(status='passages',title='QA only',url=url,passages=['Source returns new public data about shapes'],retrieved_utc='2026-12-11T01:00:00Z')
        host=Service();host.mode='down'
        agent=online8.Evidence(folder,host)
        q=dict(query='NASA Mars year sols')
        assert agent.call('search_sources',q)['status']=='snapshot'
        assert agent.call('search_sources',q)['availability']=='recent_route_failure' and host.count==1
        a=dict(url=bank8.LIVE,focus='Mars year sols')
        assert agent.call('read_source',a)['origin']=='local_index'
        assert not agent.call('read_source',a)['live_verified'] and host.count==2
        host.mode='okay';agent.route.cooldown.clear()
        assert agent.call('read_source',a)['origin']=='online_source'
        assert agent.call('search_sources',dict(query='UnrecognizableMuralX9091'))['availability']=='online_no_match'
        host.mode='barrier';assert agent.call('read_source',a)['status']=='access_barrier'
        host.mode='warning';assert agent.call('search_sources',q)['availability']=='search_provider_unavailable'
        n=host.count
        assert agent.call('search_sources',q)['availability']=='recent_route_failure' and host.count==n
        for local in ('setting','request'):
            if local=='setting':(folder/'offline-sources.flag').touch()
            else:(folder/'offline-sources.flag').unlink()
            reply=agent.call('search_sources',dict(q,offline_only=local=='request'))
            assert reply['status']=='snapshot'and reply['availability']=='offline_only'and host.count==n
        r=agent.call('read_source',dict(url='https://docs.python.org/3/library/itertools.html#itertools.batched',focus='itertools.batched strict',offline_only=True))
        assert '3.13' in str(r) and r['live_verified']is False and host.count==n
        return dict(assertions=12,offline_calls_to_provider=0)
def package_check(where,web):
    service=where/'online8.py'
    tests=software()
    with tempfile.TemporaryDirectory()as tmp:
        p=Path(tmp)
        shutil.copyfile(H/'starting.sqlite3',p/'public-references.sqlite3')
        call(service,p,[],False)
        q=('search_sources',dict(query='Mars year sols',domain='science.nasa.gov'))
        a=('read_source',dict(url=bank8.LIVE,focus='orbit year 687 Earth days sols'))
        b=('read_source',dict(url=bank8.PYDOC,focus='math.sumprod added version'))
        c=('search_sources',dict(query='TropicalMockFogBoundXL22'))
        v=call(service,p,[q,a,b,c],offline=True)
        assert [y['status']for y in v]==['snapshot','snapshot','snapshot','no_snapshot']
        assert '687'in str(v[1]) and '3.12'in str(v[2])and all(not y['live_verified'] for y in v)
        evidence=dict(control=tests,hash=sha(service),guide_only_catalog=True,forced_offline=[z['status']for z in v])
        if web:
            p2=p/'new';p2.mkdir()
            w=call(service,p2,[a,('read_source',dict(a[1],offline_only=True)),b,('read_source',dict(b[1],offline_only=True))])
            evidence['unseeded']=[]
            for j in range(0,len(w),2):
                live,cached=w[j:j+2]
                assert live['origin']=='online_source' and cached['origin']=='local_index'
                assert not cached['live_verified'] and cached['results'][0]['retrieved_utc']==live['retrieved_utc']
                evidence['unseeded'].append(dict(url=live['url'],acquired=live['retrieved_utc'],online_status=live['status'],offline_status=cached['status'],
                        same_url=live['url']==cached['results'][0]['url'],matched_stored_excerpt=any(' '.join(s.split())[:650]==cached['passages'][0] for s in live['passages'])))
            assert all(v['same_url']and v['matched_stored_excerpt']for v in evidence['unseeded'])
        return evidence
if __name__=='__main__':
    out=package_check(H,True);print(out);save(OUT/'source-qa.json',out)
