import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from checks11 import *
from local_notes import schema,serve_mcp
from sources8 import annotate
def serve(desk):
    config=read(desk/'opts.json')
    catalog=annotate(workbench.TOOLS)
    catalog.append(schema('run_project_checks','Run all current cases.json tests against the saved engine.py function in this project. Returns failed cases, actual results and hashes of the tested files. No arguments. Local isolated Python guest.',{},[]))
    # Preserve the single-function helper as a possible alternative in all sessions.
    from service10 import tools
    catalog.append(tools()[-1])
    def invoke(name,args):
        folder=Path((desk.parent/'active.txt').read_text(encoding='utf8')).resolve(strict=True)
        if folder.parent!=(desk.parent/'chats').resolve():raise ValueError('Outside temporary project')
        if name in ('read_source','search_sources'):
            return dict(status='no_snapshot',availability='offline_only',results=[],origin='local_index',live_verified=False)
        if name=='run_project_checks':
            try:out=run(folder,config['function'],config['arm'])
            except (OSError,ValueError,KeyError,RecursionError,TypeError)as exc:out=dict(status='invalid_project',passed=False,reason=str(exc)[:180])
            with (desk/'executions.jsonl').open('ab')as f:f.write(enc(out)+b'\n')
            return out
        if name=='check_saved_function':return guest10.public_check(args.get('path'),args.get('function'),args.get('cases'),folder)
        return workbench.call(name,args)
    serve_mcp('local_workbench',catalog,invoke)
if __name__=='__main__':serve(Path(sys.argv[1]))
