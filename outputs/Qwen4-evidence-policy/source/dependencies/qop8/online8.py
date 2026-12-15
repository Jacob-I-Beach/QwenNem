"""Online first for public evidence, with a bounded local reference index in the current opt-in profile."""
from pathlib import Path
import os,sys,re,json,socket,contextlib,sqlite3,urllib.parse,http.client,time
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
from sources8 import Router,Library,eligible,annotate
def workbench_location():
    # This file may be in the staged trial folder or its development source tree.
    options=(BASE.parent/'Qwen4-local/tools',BASE.parents[1]/'outputs/Qwen4-local/tools')
    return next(x for x in options if (x/'workbench.py').is_file())
sys.path.insert(0,str(workbench_location()))
import public_sources,workbench
from local_notes import serve_mcp

class Catalog(Library):
    def index(self,q,host='',url=None):
        hits=super().index(q,host,url)
        if url is not None:return hits
        # Prefer exact symbols. A single generic term such as "Python" is weak evidence.
        symbols=set(re.findall(r'\b[a-z_]\w*(?:\.[a-z_]\w*)+\b',q.lower()))
        if symbols:
            precise=[x for x in hits if any(s in (x['title']+' '+x['url']+' '+x['excerpt']).lower() for s in symbols)]
            if precise:return precise
        return hits
    def references(self,query,domain):
        # An old link is only a discovery lead. The reader must reopen it to obtain live evidence.
        terms=set(re.findall(r'\b[a-z_]\w{3,}\b',query.lower()))
        hints=[]
        for row in self.index(query,domain):
            uri=urllib.parse.urlsplit(row['url'])
            symbol=uri.fragment.lower().split('.')[-1]
            if not symbol or symbol not in terms:continue
            hints.append(dict(url=row['url'],title=row['title'],index='Saved source locator. Reopen online for current evidence.'))
        return hints[:2]
class Evidence:
    def __init__(self,home,provider=None,offline=False):
        self.home=Path(home)
        self.offline=offline
        self.provider=provider or public_sources
        self.lib=Catalog(self.home/'public-references.sqlite3')
        self.route=Router(self.lib,self.provider,offline)
    def call(self,name,args):
        if name not in ('read_source','search_sources'):return workbench.call(name,args)
        data=dict(args)
        if self.offline or os.environ.get('QWEN_RESEARCH_OFFLINE')=='1' or (self.home/'offline-sources.flag').is_file():
            data['offline_only']=True
        if name=='read_source':
            public_sources.public_url(data['url'])
            data['focus']=public_sources.clean_query(data['focus'])
        else:
            data['query']=public_sources.clean_query(data['query'])
        r=self.route.lookup(name,data)
        if r.get('availability')=='search_provider_unavailable':
            self.route.cooldown['search:'+data.get('collection','web')]=time.monotonic()+30
        if name=='search_sources'and r.get('origin')=='online_search'and data.get('collection','web')=='web':
            try:extra=self.lib.references(data['query'],data.get('domain','').strip().lower())
            except (sqlite3.Error,OSError):extra=[]
            if extra:
                seen={x['url']for x in extra}
                r['results']=(extra+[x for x in r.get('results',[])if x['url']not in seen])[:7]
                if r['status']=='no_results':
                    r['status']='saved_links_only';r['availability']='online_no_match'
                r['next']='Open the primary page before making a claim. A saved locator does not establish the answer.'
        if r.get('origin')=='online_source'and r.get('status')=='passages':
            r['next']='The source was retrieved online. Check that the returned passage supports the exact claim.'
        if r.get('origin')=='local_index':
            r['next']='Saved public excerpts only. Check relevance and date. Label any answer as based on a saved copy. When a current fact requires a live check, state that it cannot be confirmed.'
        return r
def main():
    h=Path(os.environ['QWEN_HOME'])
    if os.environ.get('QWEN_TURN_TRIAL')!='1':
        serve_mcp('local_workbench',workbench.TOOLS,workbench.call);return
    try:reader=Evidence(h)
    except (OSError,sqlite3.Error):
        # Do not let a DB failure turn an offline request into an online query.
        def checked(name,args):
            if name in ('search_sources','read_source')and (args.get('offline_only')or os.environ.get('QWEN_RESEARCH_OFFLINE')=='1' or (h/'offline-sources.flag').is_file()):
                return dict(status='local_index_unavailable',live_verified=False)
            return workbench.call(name,args)
        serve_mcp('local_workbench',annotate(workbench.TOOLS),checked);return
    serve_mcp('local_workbench',annotate(workbench.TOOLS),reader.call)
if __name__=='__main__':main()
