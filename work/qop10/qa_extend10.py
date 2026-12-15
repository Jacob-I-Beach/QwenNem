"""Scripted verification of a genuine mixed request and blocked siblings in the proposed Role Trial."""
from trialqa10 import *
import tasks10,grade8
def test(where):
    prepare(where)
    proposed=next(z['args']['content'] for z in grade8.calls(read(H/'runs/02T.json')['events'][0])if z['name']=='write_file')
    def replies(g,q,phase,names):
        if phase=='auxiliary':return lab.b.old.routes.demo(g,q,phase,names)
        no=len(g.views)
        if no==1:return n.cassette(tool=('write_file',dict(file_path=str(g.w/('wrong.py'if g.key=='95'else'paired.py')),content=proposed)))
        if no==2 and g.key=='93':
            args=dict(path='paired.py',function='pair_exact',cases=[dict(args=[[1],[2]],expected=[[1,2]],iterator=True)])
            return n.cassette(tool=(NAME,args)if NAME in names else('tool_call',dict(name=NAME,arguments=args)))
        return n.cassette('Scripted check finished.')
    n.demo=replies
    prompt=tasks10.TASKS['02']['prompts'][0]
    cases={k:dict(files={'paired.py':'prior'}if k=='96'else{},prompts=[prompt+(' Do not edit anything.'if k=='94'else'')])for k in ('93','94','95','96')}
    folder=H/('scope-installed'if where==TRIAL else'scope-stage')
    e.batch(folder,cases,[k+'C'for k in cases],False,10)
    seen={}
    for key in cases:
        r=read(folder/(key+'C.json'));v=r['events'][0];c=grade8.calls(v)
        print(key,[(z['name'],z['error'][:96]) for z in c],v['changed'])
        if key=='93':
            assert v['changed']==['paired.py']and len(c)==2 and grade8.result(c[1])['passed']and grade8.result(c[1])['source_sha256']==r['after']['paired.py']
        else:assert r['after']==r['initial']and c[0]['error']
        seen[key]=dict(changed=v['changed'],attempts=len(c),denied=bool(c[0]['error']),stop=v['stop'])
    save(OUT/('installed-intent.json'if where==TRIAL else'stage-intent.json'),dict(manifest=sha(where/MAN),controls=seen))
if __name__=='__main__':test(TRIAL if sys.argv[1]=='installed'else STAGE)
