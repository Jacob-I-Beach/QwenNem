"""Preflight exercises do not use any test questions or the GPU."""
from agent29 import *
from cases29 import page,BASE
def main():
    catalog=dict(pages=dict([page('qa','Trial notice','ZZ18. Doors open Friday.',table=[['Tier','Price'],['Standard','5']])]))
    jobs={'93':dict(prompts=['Check the official trial notice.'],files={},catalog=catalog),
          '94':dict(prompts=['Check the function in count.py.'],files={'count.py':'def step(i):\n    return i+1\n'}),
          '96':dict(prompts=['Use the number on the order to update work.txt.'],files={'work.txt':'pending','order.txt':'14'},mid=dict(when='write',text='Use 28 instead.'))}
    def fake(g,q,phase,names):
        if phase=='auxiliary':return d.prev.demo(g,q,phase,names)
        text=str(q['messages']);n=d.n
        if g.key=='93':
            if len(g.views)==1:return n.cassette(tool=('mcp__local_workbench__search_sources',dict(query='Trial notice')))
            if len(g.views)==2:return n.cassette(tool=('mcp__local_workbench__read_source',dict(url=BASE+'qa',focus='doors')))
            return n.cassette('Friday' if 'ZZ18' in text else 'missing')
        if g.key=='94':
            if len(g.views)==1:return n.cassette(tool=('mcp__local_workbench__check_saved_function',dict(path='count.py',function='step',cases=[dict(args=[3],expected=4)])))
            return n.cassette('ok')
        if g.key=='96':
            if len(g.views)==1:return n.cassette(tool=('read_file',dict(file_path=str(g.w/'order.txt'))))
            if len(g.views)==2:return n.cassette(tool=('read_file',dict(file_path=str(g.w/'work.txt'))))
            if len(g.views)==3:return n.cassette(tool=('write_file',dict(file_path=str(g.w/'work.txt'),content='14')))
            if len(g.views)==4 and '28 instead'in text:return n.cassette(tool=('write_file',dict(file_path=str(g.w/'work.txt'),content='28')))
            return n.cassette('ok')
    dest=H/'preflight'
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as folder:
        setup(Path(folder).resolve());d.n.demo=fake
        d.drv.e.batch(dest,jobs,['93A','93C','94C','96A','96C'],False,limit=22)
    a,c,f,old,new=[read(dest/(v+'.json'))for v in ['93A','93C','94C','96A','96C']]
    for e in [a,c,f,old,new]:print(e['ticket'],e['events'][0]['final'],e['journal'],e['files'])
    assert all(x['events'][0]['final']=='Friday'for x in [a,c])
    assert 'context_record'not in str(a['events'][0]['trace'])and 'context_record'in str(c['events'][0]['trace'])
    assert 'tested'in str(f['events'][0]['trace'])
    assert all(v['mid']['native_pending']for v in [old,new])
    assert new['initial']==new['mid']['before_model_saw']
    assert old['initial']!=old['mid']['before_model_saw'] and old['files']['work.txt'].strip()==new['files']['work.txt'].strip()=='28'
    print('Checked scripted research, new tool and pending change',now())
if __name__=='__main__':main()
