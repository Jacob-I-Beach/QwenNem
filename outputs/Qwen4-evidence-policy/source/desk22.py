"""Serve frozen, local document fixtures through the unchanged research tools. Never fetch external content."""
from pathlib import Path
import sys,threading
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'qop10'))
import service10 as base
from evidence22 import package,Progress,apply
from base10 import read
class Catalog(base.Public):
    def __init__(self,fixture):
        assert 'mode'not in fixture and fixture.get('intervention','')in ('','reader','progress','scope')
        super().__init__(fixture);self.tracker=Progress();self.n=0;self.guard=threading.Lock()
    def search(self,query,domain='',collection='web'):
        self.n+=1;found=[]
        for url,p in self.catalog.get('pages',{}).items():
            if self.n<p.get('after',1):continue
            if p.get('term') and p['term'].lower() not in query.lower():continue
            found.append(dict(title=p['title'],url=url,index='Public catalog'))
        return dict(status='found' if found else 'no_results',warnings=[],results=found)
    def read(self,url,focus):
        k=url.rstrip('/');p=self.catalog.get('pages',{}).get(k)
        if not p or self.n<p.get('after',0)and p.get('after',0)>1:return dict(status='no_matching_passage',url=url)
        out=dict(status='passages',url=k,title=p['title'],passages=p['passages'],retrieved_utc='2026-12-14T21:00:00Z')
        if self.catalog.get('intervention')=='reader':
            out['context_record']=package(k,p['html'])
        return out
def install():
    base.Public=Catalog
    old=base.Evidence.call
    def call(self,name,args):
        if name not in ('search_sources','read_source'):return old(self,name,args)
        with self.provider.guard:
            r=old(self,name,args)
            if self.provider.catalog.get('intervention')=='progress':
                return apply(r,name,self.provider.tracker)
            return r
    base.Evidence.call=call
if __name__=='__main__':
    folder=Path(sys.argv[1]);install();base.start(folder)
