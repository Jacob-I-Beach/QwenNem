"""Offline-only fixture for a separate study on repeated negative search results."""
from pathlib import Path
import sys,threading
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'qop10'))
import service10 as base
from base10 import read
def guidance(n):
    return (f'{n} consecutive searches returned no matching links. This is limited evidence. '
            'If there is a concrete new lead such as a distinct name, primary link or project record, follow it. '
            'Otherwise tell the user what remains unverified now. Do not guess or keep rephrasing the same query.')
def configure():
    class Frozen(base.Public):
        def __init__(self,fixture):
            assert 'mode' not in fixture
            super().__init__(fixture)
            self.guard=threading.Lock();self.query_count=0;self.empty=0
        def search(self,query,domain='',collection='web'):
            with self.guard:
                self.query_count+=1
                if self.query_count < self.catalog.get('available_on',1):
                    return dict(status='no_results',warnings=[],results=[])
                return super().search(query,domain,collection)
    base.Public=Frozen
    call=base.Evidence.call
    def observation(self,name,args):
        r=call(self,name,args)
        if name=='search_sources':
            p=self.provider
            with p.guard:
                if r.get('status')=='no_results':
                    p.empty+=1
                    if p.catalog.get('support')and p.empty>=2:
                        r.update(next=guidance(p.empty),consecutive_empty=p.empty)
                else:p.empty=0
        return r
    base.Evidence.call=observation
    return Frozen
if __name__=='__main__':
    directory=Path(sys.argv[1])
    assert not read(directory/'index.json').get('mode')
    configure()
    base.start(directory)
