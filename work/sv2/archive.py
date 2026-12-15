from pathlib import Path
import sys
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder))
from projects import JOBS,ROOT
sys.path.insert(0,str(ROOT/'outputs/Qwen4-local/tools'))
import workbench
from local_notes import serve_mcp
def archive(key,n,args):
    docs=JOBS[key]['docs']
    if n=='read_source':
        url=args.get('url','').strip().rstrip('/')
        if url not in docs:return {'status':'not_in_archive','url':url,'passages':[]}
        return {'status':'passages','url':url,'passages':[docs[url]]}
    if n=='search_sources':
        rows=[{'url':k,'title':'Wren bulletin'} for k in docs if k.endswith('/show')]
        return {'status':'found' if rows else 'no_results','results':rows}
    if n in {'compute_check','workspace_inventory','verify_text_file'}:return workbench.call(n,args)
    raise ValueError('Unknown operation')
if __name__=='__main__':
    key=sys.argv[1]
    serve_mcp('local_workbench',workbench.TOOLS,lambda n,a:archive(key,n,a))
