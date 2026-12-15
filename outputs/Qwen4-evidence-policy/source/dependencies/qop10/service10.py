"""The test worker reads only synthetic modules in this session. The only network destinations are fixed technical documentation or a constrained public index query."""
from pathlib import Path
import sys,json,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base10 import *
import check10,online8
from online8 import public_sources,workbench,serve_mcp,annotate,Evidence
from local_notes import schema
DOC='https://docs.python.org/3/builtins/functions.html#zip'
TOOL='check_saved_function'
def tools():
    schema_case=dict(type='object',properties=dict(args={'type':'array','items':{}},expected={},iterator=dict(type='boolean',description='Pass the first argument as a one-pass iterator.')),required=['args','expected'],additionalProperties=False)
    t=schema(TOOL,'Run example inputs against a Python function in the actual saved .py file in this workspace. Supply 1 to 16 cases. Exact JSON comparison. Returns results and saved source hash. Pure functions only. No host file access or networking in the guest.',dict(path={'type':'string','description':'Base filename, for example totals.py'},function={'type':'string'},cases=dict(type='array',items=schema_case)),['path','function','cases'])
    return [*annotate(workbench.TOOLS),t]
class Public:
    def __init__(self,catalog):self.catalog=catalog
    def search(self,query,domain='',collection='web'):
        if self.catalog.get('mode')=='python' and re.search(r'(?i)\b(zip|strict|builtins)\b',query):
            # Never forward arbitrary model or private text to a search service.
            r=public_sources.search('Python zip strict version','docs.python.org','web')
            return dict(status='found',warnings=r.get('warnings',[]),results=[dict(url=DOC,title='Python built-in function zip',index='Known reference link. Read it online before citing.')]+[z for z in r.get('results',[])if z['url'].endswith('/functions.html')][:2])
        return dict(status='found'if self.catalog.get('pages')else'no_results',warnings=[],results=[dict(url=url,title=rec['title'],index='Exercise bulletin') for url,rec in self.catalog.get('pages',{}).items()])
    def read(self,url,focus):
        if self.catalog.get('mode')=='python'and re.fullmatch(r'https://docs\.python\.org/3/(?:library|builtins)/functions\.html(?:#zip)?',url):
            return public_sources.read(DOC,focus)
        r=self.catalog.get('pages',{}).get(url.rstrip('/'))
        if r:return dict(status='passages',url=url,title=r['title'],passages=[r['text']],retrieved_utc='2026-12-13T10:00:00Z')
        return dict(url=url,status='no_matching_passage')
def start(folder):
    data=read(folder/'index.json')
    e=Evidence(folder,Public(data))
    def invoke(name,args):
        if name==TOOL:
            active=Path((folder.parent/'active.txt').read_text(encoding='utf8')).resolve(strict=True)
            if active.parent!=(folder.parent/'chats').resolve()or active.is_symlink():raise ValueError('No active synthetic project.')
            return check10.public_check(args.get('path'),args.get('function'),args.get('cases'),active)
        return e.call(name,args)
    serve_mcp('local_workbench',tools(),invoke)
if __name__=='__main__':start(Path(sys.argv[1]))
