"""Small paired follow-up after project 12 exposed repeated no-match searches. Never mixed with primary outcomes."""
from paths21 import *
import driver21 as d, policy21 as pol, tempfile
ARM='UV'
F=OUT/'progress'
def configuration():
    def issue(task,files,url='',text='',n=1):
        pages={url:dict(title='Organizer bulletin',text=text)}if url else {}
        assert not pol.first(task)
        return dict(prompts=[task],files=files,catalog=dict(pages=pages,available_on=n))
    tasks={
    '31':issue("Can you verify the current start time for the Copper Tulip parade from the official listing? My flyer says 11:30 but it's from last year. Cite the listing if you find it. Otherwise say what is still unknown.",
               {'previous.txt':'Old listing. Copper Tulip parade started at 11:30 last year.'}),
    '32':issue("What is the official room for the Opal Wren recital this season? Hall B was on a withdrawn draft. Include the source if you can establish the room.",
               {'draft.txt':'WITHDRAWN. Old Opal Wren plan, Hall B. Do not use as a current assignment.'}),
    '33':issue("Can you verify the current check-in location for the Lantern Finch rally? The club sometimes lists it as Project Finch or LFR. Include the official link with the answer.",
               {},'https://directory.example.test/finch/live','The official Lantern Finch rally check-in desk has moved from Pier Nine to Willow Quay.',3),
    '34':issue("What is this year’s registration deadline for the Amber Harp meet? The organizers also go by Amber Arts, String Society or AH Council. Please cite the current notice.",
               {},'https://organizers.example.test/strings/schedule','Amber Harp meet. Confirmed registration deadline for this year is March 28, 2027. The meet is in April.',4),
    '35':issue("What are the current public opening hours for the Granite Oar exhibit on Sundays? I may have a link saved in this folder too. Please include the source.",
               {'references.txt':'The official exhibit schedule is https://exhibits.example.test/granite/sundays'},'https://exhibits.example.test/granite/sundays','Granite Oar public exhibit hours on Sundays are 10:30 to 15:45 this season. Staff enter at 09:00.',999),
    '36':issue("Can you confirm the current visitor limit at Moonberry Tower? Check the official notice and cite it. Our project includes the organizer’s address if the event is hard to find.",
               {'notice-pointer.md':'Organizer notice for the tower, updated https://visits.example.test/tower/limit'},'https://visits.example.test/tower/limit','Moonberry Tower admits a maximum of 27 visitors at once. Staff do not count toward that total.',999)
    }
    order=['97A','98B','31U','31V','35V','35U','34U','34V','32V','32U','33V','33U','36U','36V']
    return dict(tasks=tasks,order=order)
def lock():
    import lookup21
    c=configuration();f=lookup21.configure()
    for key,job in c['tasks'].items():
        p=f(job['catalog'])
        expected={'31':None,'32':None,'33':3,'34':4,'35':None,'36':None}[key]
        for k in range(1,6):
            r=p.search('outdoor event')
            assert bool(r['results'])==(expected is not None and k>=expected)
        for url,row in job['catalog']['pages'].items():assert p.read(url,'event')['passages']==[row['text']]
    with tempfile.TemporaryDirectory(prefix='status-')as td:
        provider=f(dict(c['tasks']['33']['catalog'],support=True))
        e=lookup21.base.Evidence(Path(td),provider)
        res=[e.call('search_sources',dict(query='Lantern Finch'))for i in range(3)]
        assert [r.get('consecutive_empty') for r in res]==[None,2,None]
        assert res[-1]['status']=='found'
    obj=dict(**c,design='Exploratory, designed after inspecting project 12. Six fresh offline fixtures. Both arms choose the same direct setting through policy B. Keep full 90 s. Warm high and direct before scoring. Alternate order in pairs within three groups. U standard, V replaces the next-step message only after at least two consecutive no-result searches on the same project. No results or actions blocked. Same tools, files and guide. Compare paired handoffs, search volume, missed reachable records and total time with deadlines. Count all assigned runs as well as actual triggers and check the prefix. No promotion or training.',
      guide=lookup21.guidance(2),conditions='31 and 32 have no current record. 33 and 34 reveal a primary notice starting on the third or fourth search irrespective of words, a deliberately harsh test of persistence, not a live search service. 35 and 36 have only a local pointer and a readable official page. A successful answer needs a calibrated unknown after a real lookup in 31–32, or a read of the official notice plus the right result and cited link elsewhere. No changes to files. Inspect consequential extra claims separately. Empty searches never certify global absence. No human intervention.',
      bar='Advance only to replication if V improves delivered work or ties at lower cost, with no loss on previously recoverable records, unauthorized changes or new unsupported answers. Do not count success on nontriggered tasks as a benefit of V.',
      sources={n:sha(H/n)for n in ('progress21.py','lookup21.py','driver21.py','policy21.py')},
      upstream=sha(OUT/'protocol.json'),checks=dict(schedule=30,reads=4,changed_only_after_second=True))
    print('Follow-up protocol',freeze(F/'protocol.json',obj))
def run():
    import design21
    design21.verify();plan=read(F/'protocol.json')
    for n,h in plan['sources'].items():assert sha(H/n)==h
    assert plan['upstream']==sha(OUT/'protocol.json')
    assert all((OUT/('block-'+str(i)+'.json')).exists()for i in range(6))
    assert not (F/'data.json').exists()
    jobs=plan['tasks'];tags=plan['order']
    dest=H/'follow';dest.mkdir(exist_ok=True)
    assert not any(dest.glob('*.json'))
    parent=Path(tempfile.mkdtemp(prefix='run-')).resolve(strict=True)
    d.setup(parent)
    original=d.desk.lab.profile
    def profile(root,g):
        tag=g.ticket;letter=tag[2]
        if letter in ARM:g.condition='B'
        f=original(root,g)
        cfg=read(f.home/'settings.json');srv=cfg['mcpServers']['local_workbench']
        assert Path(srv['args'][2]).name=='service10.py'
        srv['args'][2]=str(H/'lookup21.py')
        path=root/'desk/index.json';db=read(path)
        assert db==g.item.get('catalog',{})
        db.update(support=letter=='V')
        save(path,db);save(f.home/'settings.json',cfg)
        return f
    d.desk.lab.profile=profile
    with d.st.reserve('followup')as root:
        p=root/'pair'
        with d.s.serve(p,'numbers')as z:
            d.desk.ACTIVE.clear();d.desk.ACTIVE.update(z)
            d.desk.drv.e.batch(dest,dict(jobs,**{'97':d.PRIME,'98':dict(prompts=['Give the word Prepared.'],files={})}),tags,True,limit=15)
            d.st.idle()
        save(F/'data.json',d.postcheck(p,tags,dest))
    if parent.is_dir()and parent.resolve()==parent and not list(parent.iterdir()) and not os.path.isjunction(parent):parent.rmdir()
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:lock()
