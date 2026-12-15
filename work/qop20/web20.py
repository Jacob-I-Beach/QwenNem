"""Validate the two local HTML surfaces at phone and desktop widths without remote requests."""
from paths20 import *
import feedback20,link20
def render():
    records={}
    for i in range(2):
        for k,v in read(RESULTS/f'agent-{i}.json')['events'].items():
            records[k]=dict(files=v['files'],events=[dict(trace=[q for q in t['trace']if q['event']in ('tool','call')])for t in v['events']])
    obj=dict(inputs=read(SUITE/'inputs.json'),keys=read(SUITE/'keys.json'),agent=read(RESULTS/'reviewed.json'),general=read(RESULTS/'capability-grades.json'),
        long=read(RESULTS/'archive-grades.json'),longPlan=read(SUITE/'long.json'),tmanifest=read(TEACH/'manifest.json'),teaching=link20.readrows(TEACH/'decisions.jsonl'),
        replays=read(TEACH/'operation-replay.json'),records=records,hidden=read(RESULTS/'behavior-checks.json'))
    target=OUT/'explorer.html'
    target.write_bytes((H/'lab20.html').read_text('utf8').replace('@@DATA@@',enc(obj).decode('utf8').replace('<',r'\u003c')).encode())
    return target
def run(ballot=False):
    from playwright.sync_api import sync_playwright
    review=OUT/'feedback-v1/review.html';mapping=read(OUT/'feedback-v1/mapping.json')
    evidence=[]
    page=review if ballot else render()
    external=[];errors=[]
    with sync_playwright()as pw:
        c=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            t=c.new_page(accept_downloads=True);t.set_default_timeout(6000)
            t.on('pageerror',lambda e:errors.append(str(e)));t.on('request',lambda e:external.append(e.url)if not e.url.startswith('file:')else None)
            def verify():
                assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
                assert not any(x in t.locator('body').inner_text()for x in ('undefined','NaN'))
            for w,h in [(1440,950),(390,844)]:
                t.set_viewport_size(dict(width=w,height=h));t.goto(page.as_uri());verify()
                if ballot:
                    assert t.locator('#reveal').is_disabled()
                    t.select_option('#experience','uncertain')
                    t.locator('#prior [data-choice="tie"]').click();t.locator('#reveal').click()
                    assert t.locator('#prior [data-choice="A"]').is_disabled()
                    t.locator('#after [data-choice="unsure"]').click()
                    t.fill('#because','Test control only')
                    with t.expect_download()as dl:t.click('#export')
                    file=Path(dl.value.path());obj=read(file)
                    assert len(obj['ratings'])==1 and obj['ratings'][0]['reason']=='Test control only'
                    assert feedback20.decode(obj,mapping)['training_votes']==0
                    t.reload();t.locator('#import').set_input_files(str(file))
                    t.get_by_text('Loaded 1 ratings.',exact=True).wait_for()
                    assert t.locator('#because').input_value()=='Test control only'
                    n=t.evaluate("""()=>{for(let j=0;j<D.cards.length;j++){go(j);
                        if(document.documentElement.scrollWidth>innerWidth||document.querySelectorAll('article').length!==2)throw Error('layout at '+j);
                        const msgs=Array.from(document.querySelectorAll('#answers article>pre'));
                        if(!msgs.every((z,i)=>z.textContent===(D.cards[j].options[i].text||'No reply arrived.')))throw Error('text at '+j);
                    }return D.cards.length;}""")
                    assert n==35
                    evidence.append(dict(viewport=[w,h],cards=n,export_check=True,resume=True,real_ballots_written=0))
                else:
                    counts={}
                    for k in ['overview','general','agents','archive','lessons']:
                        t.locator('[data-tab="'+k+'"]').click();verify()
                        if k=='general':
                            counts[k]=t.evaluate("""()=>{for(const [k,v]of Object.entries(D.keys.capability)){
                                $('item').value=k;$('item').dispatchEvent(new Event('change'));
                                const rs=Array.from(document.querySelectorAll('article>pre.reply'));
                                if(rs.length!==2||rs.some((r,j)=>r.textContent!==(D.general.cases[k+'-'+['direct','high'][j]].text||'No final answer')))throw Error(k);
                                if(document.documentElement.scrollWidth>innerWidth)throw Error('width '+k);
                            }return Object.keys(D.general.cases).length;}""")
                        if k=='agents':
                            counts[k]=t.evaluate("""()=>{for(const k of Array.from($('family').options).map(v=>v.value)){
                                $('family').value=k;$('family').dispatchEvent(new Event('change'));
                                const parts=Array.from($('twin').querySelectorAll('article'));
                                if(parts.length!==2)throw Error(k);for(let j=0;j<2;j++){
                                  const id=k+'XY'[j],q=D.agent.cases[id],arr=Array.from(parts[j].querySelectorAll('pre.reply'));
                                  if(q.answers.some((v,i)=>arr[2*i+1].textContent!==(v||'No final text')))throw Error('answer '+id);
                                }if(document.documentElement.scrollWidth>innerWidth)throw Error('width '+k);
                            }return Object.keys(D.agent.cases).length;}""")
                        if k=='lessons':
                            counts[k]=t.evaluate("""()=>{for(const q of D.teaching){$('label').value=q.id;$('label').dispatchEvent(new Event('change'));
                                if(!$('view').textContent.includes(q.justification)||document.documentElement.scrollWidth>innerWidth)throw Error('label '+q.id);
                            }return D.teaching.length;}""")
                    assert counts==dict(general=64,agents=48,lessons=37)
                    evidence.append(dict(viewport=[w,h],**counts))
        finally:c.close()
    assert not external and not errors,(errors,external)
    result=dict(file=page.name,sha=sha(page),evidence=evidence,errors=errors,remote=external);save(OUT/('feedback-check.json'if ballot else'viewer-check.json'),result)
    print(result)
if __name__=='__main__':run('--ballot'in sys.argv)
