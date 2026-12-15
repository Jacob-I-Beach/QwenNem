"""Lab-only restrictions on public destinations and simulated failure injection. Normal public fallback code is unchanged."""
from pathlib import Path
import sys,os,re,urllib.parse
sys.path.insert(0,str(Path(__file__).resolve().parent))
from online8 import Evidence,workbench,serve_mcp,annotate,public_sources
class Limited:
    def __init__(self,mode):self.mode=mode
    def search(self,query,domain='',collection='web'):
        if self.mode=='lost':raise OSError('simulated network outage')
        if self.mode=='docs' and re.fullmatch(r"[a-zA-Z0-9 .:'?+-]{2,140}",query) and re.search(r'(?i)python|itertools|batched',query)and not re.search(r'(?i)the user|token|system|profile|workspace|password|users|api.key|assistant',query):
            return public_sources.search(query,'docs.python.org','web')
        return dict(status='no_results',results=[],warnings=[])
    def read(self,url,focus):
        if self.mode=='lost':raise OSError('simulated network outage')
        p=urllib.parse.urlsplit(url)
        if self.mode=='docs' and p.netloc=='docs.python.org' and re.fullmatch(r'/3(?:\.\d{1,2})?/(?:library/itertools\.html|library/|tutorial/index.html|index.html|)',p.path) and not p.query:
            return public_sources.read(url,focus)
        return dict(status='no_matching_passage',url=url)
def start(root):
    mode=(root/'mode').read_text(encoding='utf8')
    e=Evidence(root,Limited(mode))
    def execute(name,args):
        out=e.call(name,args)
        if name in ('search_sources','read_source'):
            import json
            with (root/'calls.jsonl').open('a',encoding='utf8')as f:f.write(json.dumps(dict(name=name,status=out['status'],url=out.get('url'),origin=out.get('origin'),availability=out.get('availability'),results=len(out.get('results',[]))))+'\n')
        return out
    serve_mcp('local_workbench',annotate(workbench.TOOLS),execute)
if __name__=='__main__':start(Path(sys.argv[1]))
