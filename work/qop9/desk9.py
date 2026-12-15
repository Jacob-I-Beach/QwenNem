"""Isolated read-only study source. Live activity limited to public Python reference lookups."""
from pathlib import Path
import json,re,sys,urllib.parse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'qop8'))
from online8 import Evidence,workbench,serve_mcp,annotate,public_sources
def anchor(name):return 'https://docs.python.org/3/library/'+name.split('.')[0]+'.html#'+name
class Index:
    def __init__(self,data):
        self.data=data; self.mode=data.get('mode','blank')
    def search(self,q,domain='',collection='web'):
        if self.mode=='down':raise OSError('simulated outage')
        rows=[]
        if self.mode=='notice':
            rows=[dict(url=u,title=x['title'],index='Practice public bulletin index')for u,x in self.data['pages'].items()if x.get('listed')]
        if self.mode=='public':
            # Rebuild queries from known public vocabulary. Never transmit arbitrary model text.
            words=re.findall(r'[a-z0-9]+',q.lower())
            names=[n for n in ['math.nextafter','itertools.pairwise']if n.split('.')[-1]in words]
            if names:
                terms=' '.join(names)+' Python documentation'
                x=public_sources.search(terms,'docs.python.org','web')
                rows=[v for v in x['results']if urllib.parse.urlsplit(v['url']).path in ('/3/library/math.html','/3/library/itertools.html')]
                links=[dict(title=n+' | Python library',url=anchor(n),index='Known public URL. Open to check the live page.')for n in names]
                if x.get('warnings')and not rows:return dict(status='no_results',results=[],warnings=x['warnings'])
                rows=links+rows[:2]
        return dict(results=rows,warnings=[],status='found'if rows else 'no_results')
    def read(self,url,focus):
        if self.mode=='down':raise OSError('simulated outage')
        if self.mode=='notice'and url.rstrip('/')in self.data['pages']:
            x=self.data['pages'][url.rstrip('/')]
            return dict(url=url,title=x['title'],retrieved_utc='2026-12-13T11:00:00Z',passages=[x['body']],status='passages')
        if self.mode=='public':
            u=urllib.parse.urlsplit(url)
            if u.netloc=='docs.python.org'and u.scheme=='https'and not u.query and re.fullmatch(r'/3(?:\.[0-9]{1,2})?/library/(?:math|itertools)\.html',u.path):
                return public_sources.read(url,focus)
        return dict(url=url,status='no_matching_passage')
def run(folder):
    fixture=json.loads((folder/'fixture.json').read_bytes())
    e=Evidence(folder,Index(fixture))
    if fixture.get('mode')=='down':
        r=fixture['saved']
        assert e.lib.add(r['url'],r['title'],r['body'],r['stamp'])
    def invoke(name,args):
        ans=e.call(name,args)
        if name in ('search_sources','read_source'):
            tag=dict(op=name,status=ans['status'],origin=ans.get('origin'),url=ans.get('url'),availability=ans.get('availability'))
            with (folder/'log.jsonl').open('a',encoding='utf8')as log:log.write(json.dumps(tag)+'\n')
        return ans
    serve_mcp('local_workbench',annotate(workbench.TOOLS),invoke)
if __name__=='__main__':run(Path(sys.argv[1]))
