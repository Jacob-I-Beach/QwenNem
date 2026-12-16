"""Same local mock public sources for every arm. No provider routes or private notes."""
from pathlib import Path
import sys,json
folder=Path(__file__).resolve().parent
for n in [10,15,22]:sys.path.insert(0,str(folder.parent/f'qop{n}'))
import desk22
from desk22 import base
import bridge15
def serve(root):
    options=base.read(root/'index.json')
    plus=options.get('intervention')=='reader'
    assert 'mode'not in options
    desk22.install()
    if not plus:
        base.tools=lambda:base.workbench.TOOLS
    else:
        old=base.Evidence.call
        def wrapped(self,name,args):
            if name=='workspace_inventory' and 'directory'in args:
                v=bridge15.folder_args(dict(folder=args['directory']))
                args=dict(args,directory=v['folder'])
            result=old(self,name,args)
            if name=='search_sources'and result.get('status')=='no_results':
                result=dict(result,next='Try one more precise public title or changed keyword if it would help. An empty search cannot establish an absence.')
            return result
        base.Evidence.call=wrapped
    base.start(root)
if __name__=='__main__':serve(Path(sys.argv[1]))
