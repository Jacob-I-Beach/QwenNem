"""No inference. Recreate the old test tool groups and published final answers in a fresh Desktop test profile."""
from events9 import *
import grade8
prior=read(PREV/'primary-sessions.json')
def simulation(g,q,phase,names):
    if 'respond_in_schema'in names:return lab.b.old.routes.demo(g,q,phase,names)
    if phase=='auxiliary':return n.cassette('Auxiliary test reply.')
    tag=g.key+('C' if g.key in ('05','14')else 'T')
    ev=prior[tag]['events'][0]
    j=len(g.views)-1
    acts=[x['actions']for x in ev['views']]
    if getattr(g,'demo_seconds',0)>60 and j<len(acts):
        target=ev['views'][j]['at_release']
        time.sleep(max(0,target-lab.clock(g)))
    if j>=len(acts)or not acts[j]:return n.cassette(ev['final']if j==len(acts)-1 else 'Done.')
    prev=sum(map(len,acts[:j]))
    group=grade8.calls(ev)[prev:prev+len(acts[j])]
    chunks=[]
    for i,z in enumerate(group):
        name=acts[j][i];args=z['args']
        if name not in names:
            full=next((nm for nm in names if nm.endswith('__'+z['name'])),name)
            if full not in names:name,args='tool_call',dict(name=full,arguments=args)
            else:name=full
        line=n.cassette(tool=(name,args))
        obj=json.loads(line[0][6:])
        c=obj['choices'][0]['delta']['tool_calls'][0]
        c['index']=i;c['id']='mock_'+str(prev+i)
        chunks.append(c)
    obj['choices'][0]['delta']['tool_calls']=chunks
    return [('data: '+n.compact(obj)+'\n\n').encode(),*line[1:]]
if __name__=='__main__':
    runner8.setup();attach();n.demo=simulation
    if '--timed' in sys.argv:batch(H/'timed',grade8.TASKS,['08T','12T'],False,90)
    else:batch(H/'reproductions',grade8.TASKS,sys.argv[1:]or['08T','12T','05C','14C'],False,8)
