"""Drop only the observer's event connection inside synthetic test agents. A normal session remains a control."""
from events9 import *
import recovery9,retrace9,repro9
def run():
    runner8.setup();attach();n.demo=retrace9.event_trace
    recovery9.install()
    def subscribe(f,sid,client,pipe,ready):
        class Forward:
            def put(self,v):
                ev=v[1];kind=ev.get('type')
                if f.gateway.condition=='D' and kind=='session_update'and (ev.get('data',{}).get('update',{}).get('sessionUpdate')=='agent_thought_chunk'):
                    raise requests.ConnectionError('Injected test observer disconnect')
                pipe.put(v)
        feed(f,sid,client,Forward(),ready)
    lab.listener=subscribe
    batch(H/'repair',repro9.grade8.TASKS,['08D','12D','12T','08T'],False,6)
    summary={}
    for p in sorted((H/'repair').glob('*.json')):
        v=read(p)['events'][0];c=v['channel'];expected=repro9.prior[p.stem[:2]+'T']['events'][0]
        print(p.stem,c['channel'],v['stop'],c['lost'],flush=True)
        assert v['stop']=='end_turn'and v['final']==expected['final']
        assert len(v['calls'])==len(expected['calls'])
        if p.stem.endswith('D'):
            assert c['channel']=='saved_result'and c['stored_confirmation']['final_sha256']==digest(v['final'].encode())
        else:assert c['channel']=='event'
        summary[p.stem]=dict(channel=c['channel'],s=v['wall_s'],lost=c['lost'],calls=len(v['calls']),answer_sha=digest(v['final'].encode()),stop=v['stop'])
    assert len(summary)==4
    save(OUT/'repair.json',dict(script=sha(H/'recovery9.py'),negative_checks=recovery9.controls(),replays=summary,
       scope='Isolated, single-turn test observer extension. Two forced event disconnects and two ordinary event streams with scripted final responses. Does not change Desktop or the ordinary app, authorize actions, retry the job, or certify the screen.'))
if __name__=='__main__':run()
