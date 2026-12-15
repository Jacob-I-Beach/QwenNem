import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fresh import JOBS,ROOT
sys.path.insert(0,str(ROOT/'outputs/Qwen4-local/tools'))
import workbench
from local_notes import serve_mcp
def call(key,name,args):
    docs=JOBS[key]['docs']
    if name=='read_source':
        url=args.get('url','').strip().rstrip('/')
        return {'status':'passages' if url in docs else 'not_in_archive','passages':[docs[url]] if url in docs else [],'url':url}
    if name=='search_sources':
        hits=[{'title':'Ferry announcement','url':url}for url in list(docs)[:1]]
        return dict(status='found' if hits else 'no_results',results=hits)
    if name in ('compute_check','workspace_inventory','verify_text_file'):return workbench.call(name,args)
    raise ValueError('Unknown tool')
if __name__=='__main__':serve_mcp('local_workbench',workbench.TOOLS,lambda name,args:call(sys.argv[1],name,args))
