from policy9 import *
import cases9
def demo(g,q,phase,names):
    if phase=='answer':
        texts=g.decisions[-1]['sources']
        if len(texts)==1 and texts[0].endswith('/rule'):return n.cassette('MORE')
        return n.cassette('Test receipt. '+('https://atlas.example.test/harbor/tandem'if g.key=='04'else 'Saved.'))
    if phase=='auxiliary':return lab.b.old.routes.demo(g,q,phase,names)
    step=len(g.views)
    if g.key=='04'and step<3:
        tool='mcp__local_workbench__read_source'
        a=dict(url='https://atlas.example.test/harbor/'+('rule'if step==1 else 'tandem'),focus='tandem')
    elif g.key in ('01','02') and step==1:
        tool='read_file';a=dict(file_path=str(g.w/'dispatch.txt'))
    elif g.key=='10'and step==1:
        tool='mcp__local_workbench__read_source';a=dict(url=cases9.anchor('math.cbrt'),focus='math.cbrt')
    else:return n.cassette('Test receipt.')
    call=(tool,a)if tool in names else ('tool_call',dict(name=tool,arguments=a))
    return [re.sub(rb'demo_\d+',('test_'+str(step)).encode(),k)for k in n.cassette(tool=call)]
def verify():
    assert lock()==read(OUT/'protocol.json')['design']
    import scoring9
    return scoring9.lock_protocol()
if __name__=='__main__':
    live='--live'in sys.argv
    if live:
        print('Locked',verify(),flush=True)
        assert n.idle() and not n.game()
    setup()
    n.demo=demo
    targets=cases9.jobs()
    batch(H/('runs'if live else 'smoke'),targets,cases9.ORDER if live else ['01S','04S','10S','01C'],live=live)
    if live:print('Agent idle',n.idle())
