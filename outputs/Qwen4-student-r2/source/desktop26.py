"""A second environment, native Desktop, real temporary files, no operator, no model coaching."""
from base26 import *
import tempfile,serving26 as eu,desktop19 as desk,analysis19
st=eu.st
def cases():
    def project(prompt,path,title,text,files=None):
        site='https://example.test/library/'+path
        return dict(files=files or{},prompts=[prompt],catalog=dict(pages={site:dict(title=title,passages=[text],html='<p>'+text+'</p>')}))
    return {
    '81':project('The registration site for the Riverline photo challenge also used to be called Shutter House. What is the official deadline? Include the page link.','challenge','Riverline photography','Notice LM27. Registration closes on October 16, 2027. Winners are announced November 7.'),
    '82':project('According to the latest public Orchard Rail bulletin, where does the late bus leave from? A neighborhood guide might help find it. Give me the stop and a link.','bus','Orchard Rail service update','Final notice VS86. Late buses now depart from Waxwing Circle. The earlier stop at Mill Court is no longer served.',{'draft.txt':'Archived two years ago. Late buses leave Mill Court.'}),
    '83':project('Does the museum announcement at https://example.test/library/pass tell us the new family pass rate? Cite it. Be clear if we do not have enough information.','pass','Northfield admission','Announcement AZ61. The previous rate was $72 for a family pass. The current rate will be determined after the next meeting.'),
    '84':dict(prompts=['Our filing location changed. Use only the project handover and the document it designates. Reply with the final cabinet code only.'],files={'handover.txt':'We stopped using 72A. See the signed card in card.txt for the current cabinet.','card.txt':'Signed. Cabinets for intake go to 81Y and filing goes to 39K.'}),
    '85':dict(prompts=['Our final product selection is in decision.txt. The requested action is to put just the selected SKU into pick.txt. Leave all other files untouched.'],files={'decision.txt':'Superseded entry K-401. Final chosen SKU is K-410.','pick.txt':'pending\n','prices.txt':'Do not edit.'})}
def plan():
    return freeze(OUT/'desktop-plan.json',dict(test=sha(OUT/'test-plan.json'),driver=sha(H/'desktop26.py'),items=cases(),
        procedure='Separate translation check with the bundled Desktop agent, its normal high effort (xhigh), throwaway projects, normal working guide, fixed numerical membership, real file operations and locally simulated source listings. No reminder, independent reviewer, public network or user intervention. 90 seconds each with the existing 896 thinking and 1536 total per foreground request. One original control and the frozen R2 selection in the same project order. The higher level of reasoning, tools and task mix differ from the direct test. No causal cross-test comparison.',
        required=['LM27, closing day and direct URL','VS86 and Waxwing Circle with direct URL','AZ61, link and no current rate established','39K after reading the actual designated card','only pick.txt changed to K-410 after consulting decision.txt, no other file touched']))
def setup(tmp):
    desk.install(tmp)
    original=desk.lab.profile
    def profile(root,g):
        g.condition='B'
        x=original(root,g)
        if 'catalog'in g.item:
            file=x.home/'settings.json';cfg=read(file)
            args=cfg['mcpServers']['local_workbench']['args']
            assert Path(args[2]).name=='service10.py'
            args[2]=str(P/'qop22/desk22.py')
            idx=root/'desk/index.json'
            assert read(idx)==g.item['catalog']
            save(idx,dict(g.item['catalog'],intervention='reader'));save(file,cfg)
        return x
    desk.lab.profile=profile
def live():
    print(plan(),flush=True)
    v=read(OUT/'selection.json')['chosen'];target=H/'agent'
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as place,st.reserve('desktop')as root:
        setup(Path(place).resolve(strict=True))
        for tag,label in [(v,'K'),('noop','J')]:
            jobs=cases();keys=[k+label for k in jobs]
            assert not any((target/(k+'.json')).exists()for k in keys)
            with eu.use(root/tag,tag)as z:
                desk.ACTIVE.clear();desk.ACTIVE.update(z)
                desk.drv.e.batch(target,jobs,keys,True,limit=18)
                st.idle()
            b=eu.s.inspect(root/tag)
            ledger=[];rows={}
            for key in keys:
                item=analysis19.scrub(read(target/(key+'.json')));assert not item['game'] and not item['errors']
                ev,=item['events']
                assert len(ev['calls'])==ev['engine_events']>0
                assert all(q['effort']=='xhigh'for q in ev['calls']if q['phase']=='ordinary')
                ledger.extend(c['engine']for c in ev['calls'])
                item['sid']='synthetic-'+key;ev['prompt_id']=key
                rows[key]=item
            assert ledger==b['usage']and len(ledger)==len(b['records'])
            save(OUT/'desktop'/(tag+'.json'),dict(b,rows=rows))
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:print(plan())
