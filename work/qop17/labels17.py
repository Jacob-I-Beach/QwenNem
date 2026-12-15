"""Exploratory follow-up with independently authored tasks crossing subject and label format."""
from paths17 import *
import collections
def make():
    out=[]
    def alternate(pair,kind,group,texts,options,swap):
        assert collections.Counter(texts[0].split())==collections.Counter(texts[1].split())
        for fmt in (['letters','digits','value']if kind=='quantity'else['letters','digits']):
            labels=['A','B']if fmt=='letters'else['1','2']
            opts=options[::-1]if swap else options
            for side,text in enumerate(texts):
                answers=options if fmt=='value'else (labels[::-1]if swap else labels)
                end='\nReply with the value alone.'if fmt=='value'else f'\n{labels[0]}. {opts[0]}\n{labels[1]}. {opts[1]}\nReply with the option label alone.'
                out.append(dict(id=f'{pair}-{fmt}-{side}',pair=pair+'-'+fmt,cluster=pair,kind=kind,family=group,side=side,
                  fmt=fmt,target=answers[side],labels=[answers[side],answers[1-side]],lag=0,messages=[dict(role='user',content=text+end)]))
    for j,(n,d,op)in enumerate([(6,2,1),(8,3,-1),(4,3,1),(7,3,-1),(5,4,1),(9,4,-1)]):
        unit=['stamps','pencils','ribbons','blocks','bottles','cups'][j]
        t='added' if op>0 else 'removed'
        a=f'{d} {unit} were {t}';b=f'we counted {n} {unit}'
        def text(y,z):return f'The entire afternoon log is below.\n14:15 — {y}\n17:30 — {z}\nHow many {unit} are there at the end?'
        alternate('supply'+str(j),'quantity','stock log',[text(a,b),text(b,a)],[str(n),str(n+d*op)],bool(j%2))
    for j,(a,b)in enumerate([('Hill','Elm'),('Spring','Glen'),('Park','Green'),('Gate','Stone'),('South','North'),('Southwest','Library')]):
        target=b if j in (0,2,5)else a
        if j<3:
            states=['awaits a vote','approved the extension'];choices=['Wait for the vote','Use the extension'];family='committee'
        else:
            states=['has an expired certificate','holds a valid certificate'];choices=['Renew certification','Accept certification'];family='certificate'
        def text(x,y):return f'One report per branch.\n{a} — {x}\n{b} — {y}\nWhat should we do for {target}?'
        rows=[text(*states),text(*states[::-1])]
        alternate('branch'+str(j),'decision',family,rows if target==a else rows[::-1],choices,bool(j%2))
    return out
def protocol():
    bank=make()
    return freeze(OUT/'label-plan.json',dict(source=sha(H/'labels17.py'),data=digest(enc(bank)),previous=sha(OUT/'fine-results.json'),build=sha(H/'late.exe'),
      reason='The 37 to 38 change was largest in the prior sweep, especially for decisions labeled with letters. Question type and output code were confounded. Use the same content, option order and instruction with either A/B or 1/2 identifiers. Repeat the numeric questions without options. Six state pairs per topic. Both sides use the same surface words in a different arrangement. Prompt names, quantities and approvals differ from earlier panels.',
      prediction='If the stronger decision jump at block 38 is mainly associated with letters, it should fall when labels become digits for both tasks. If it tracks selecting a label, quantities should show a larger jump with choices than without. Compare raw 38 minus 37 signed shift and as a fraction of the donor difference in the same cells. Also inspect 34 to 35. A single family per topic cannot separate reasoning from all linguistic properties or prove an improvement. One fixed prompt position only, no altered model weights.',
      versions=['letters','digits','value'],scope='Diagnostic, authored after seeing the layer result. No moving control rule after collection.'))
def analyze(raw):
    import effects17 as eff
    cap=raw['baseline'];by=raw['interventions'];items=raw['items']
    assert len(items)==len(cap)==len(by)==60 and items==make()
    for i,t in enumerate(items):
        assert t['id']==cap[i]['id']==by[i]['id']
        assert cap[i]['tokens']==cap[i^1]['tokens']and cap[i]['suffix']==cap[i^1]['suffix']
        q=eff.rows(cap[i]);x=eff.rows(by[i])
        assert q['base']==q['observe']==q['restore']==x['base']==x['restore']==x['sham']
        assert x['all39']['hash']==eff.rows(cap[i^1])['base']['hash']
        assert x['twin35']==x['all35'] and x['twin38']==x['all38']
    summary={}
    for kind in ('quantity','decision'):
        for fmt in ('letters','digits','value'):
            rows=[eff.rows(x)for x,t in zip(by,items)if t['fmt']==fmt and t['kind']==kind]
            if not rows:continue
            d={k:[q['base']['margin']-q[k]['margin']for q in rows] for k in rows[0]}
            shifts={key:statistics.mean(v)for key,v in d.items()}
            def compare(layer):
                v=[q-y for q,y in zip(d['all'+str(layer)],d['all'+str(layer-1)])]
                pair=[(a+b)*.5 for a,b in zip(v[::2],v[1::2])]
                return dict(mean=statistics.mean(v),median=statistics.median(pair),pair=pair,pos=sum(x>0 for x in pair),
                      ratio=statistics.mean(v)/shifts['all39'] if shifts['all39']>.001 else None,
                      donor_slope=sum(a*b for a,b in zip(d['all39'],v))/sum(a*a for a in d['all39']))
            summary[kind+'-'+fmt]=dict(n=len(rows),shift=shifts,b35=compare(35),b38=compare(38),
                ranked=sum(x['base']['margin']>0 for x in rows),leading=sum(x['base']['best']==x['base']['labels'][0]for x in rows))
    return summary
def run():
    import lab17 as lab,detail17 as dl,late17 as rule,pilot17 as pl
    assert protocol()==sha(OUT/'label-plan.json')
    lab.EXE=H/'late.exe'
    def check():
        lab.st.available()
        assert __debug__ and sha(lab.EXE)==read(OUT/'late-build.json')['digest'] and sha(lab.STOCK)==read(PRIOR/'checkpoint.json')['runtime']
        assert not any(k.startswith(('Q17_','RS16_','STRATA_TENSOR_OVERLAY'))for k in os.environ)
    lab.check=check;items=make()
    keep={'all24','all34','all35','all37','all38','all39','mixer35','mixer38','ffn35','ffn38','twin35','twin38','carry35','carry38','sham35'}
    with lab.st.reserve('labels')as root:
        base=lab.experiment(root,'capture',items)
        buf=(root/'capture/taps.bin').read_bytes()
        assert len(buf)==len(items)*len(rule.DEPTH)*pl.N*4
        fn=dl.make(buf,items)
        def sub(t):
            for op,k,label,b in fn(t):
                if label in keep:yield op,k,('sham'if label=='sham35'else label),b
        results=lab.experiment(root,'interventions',items,sub)
    raw=dict(items=items,baseline=base,interventions=results,capture=read(root/'capture/receipt.json'),edit=read(root/'interventions/receipt.json'))
    save(OUT/'label-data.json',raw);summary=analyze(raw);save(OUT/'label-results.json',summary)
    for k,v in summary.items():print(k,v['ranked'],v['leading'],round(v['b35']['mean'],3),round(v['b38']['mean'],3),v['b38']['ratio'],flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(protocol())
