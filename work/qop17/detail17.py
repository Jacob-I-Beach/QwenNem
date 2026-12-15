"""Same last token, two simultaneous interchange points. Adjacent and non-adjacent controls."""
from paths17 import *
import lab17 as lab,pilot17 as pl,late17 as rule,cases17 as cases,effects17
def make(buf,items):
    width=pl.N*4
    def get(i,block):
        at=(len(rule.DEPTH)*i+rule.DEPTH.index(block))*width
        return buf[at:at+width]
    def patch(t):
        i=next(j for j,r in enumerate(items)if r['id']==t['id'])
        for layer in rule.DEPTH:yield 6,layer,'all'+str(layer),get(i^1,layer)
        for layer in rule.CENTERS:
            donor=get(i^1,layer);recipient=get(i,layer)
            for num,name in [(2,'mixer'),(5,'ffn')]:
                yield num,layer,name+str(layer),donor
            # op 8 copies prior x, mo, inj from one slot record, then current mixer from the same buffer.
            prev=get(i^1,layer-1)
            yield 8,layer,'twin'+str(layer),donor[:8192]+prev[8192:]
            yield 8,layer,'carry'+str(layer),recipient[:8192]+prev[8192:]
            if layer in (31,35,39):
                yield 9,layer,'from24twin'+str(layer),donor[:8192]+get(i^1,24)[8192:]
                yield 9,layer,'from24hold'+str(layer),recipient[:8192]+get(i^1,24)[8192:]
        yield 8,35,'sham35',get(i,35)[:8192]+get(i,34)[8192:]
    return patch
def analyze(raw):
    items=raw['items']; rr=[pl.scores(r) for r in raw['interventions']]
    assert len(items)==len(rr)==48
    original=read(OUT/'new-activation.json');baseline=raw['baseline']
    for i,t in enumerate(items):
        v=pl.scores(baseline[i]);z=rr[i];previous=pl.scores(original['interventions'][i])
        assert v['base']==v['observe']==v['restore']==z['base']==z['restore']==z['sham35']==previous['base']
        assert z['all39']['hash']==rr[i^1]['base']['hash']
        for tag in set(z)&set(previous):assert z[tag]==previous[tag],(i,tag)
    output={}
    for typ in ['quantity','decision']:
        ind=[i for i,t in enumerate(items)if t['kind']==typ]
        def shift(tag):return [rr[j]['base']['margin']-rr[j][tag]['margin']for j in ind]
        def summary(tag):
            base=shift(tag)
            return dict(movement=statistics.mean(base),median=statistics.median(base),
                crossings=sum((rr[j]['base']['margin']>0)!=(rr[j][tag]['margin']>0)for j in ind),
                toward=sum(rr[j]['base']['margin']>0 and rr[j][tag]['margin']<0 for j in ind),
                flipped_head=sum(rr[j]['base']['best']!=rr[j][tag]['best']for j in ind))
        table={tag:summary(tag)for tag in rr[0]}
        increments={}
        for i in rule.CENTERS:
            tag='all'+str(i);prev='all'+str(i-1)
            delta=[u-v for u,v in zip(shift(tag),shift(prev))]
            pairs=[(a+b)/2 for a,b in zip(delta[::2],delta[1::2])]
            increments[str(i)]=dict(mean=statistics.mean(delta),median=statistics.median(pairs),
                counts=sum(x>0 for x in pairs),groups=[statistics.mean(pairs[:6]),statistics.mean(pairs[6:])],
                twins_exact=sum(rr[j]['twin'+str(i)]['hash']==rr[j][tag]['hash'] for j in ind),n=len(ind))
        passed=increments['35']['mean']>max(0,*[increments[s]['mean']for s in ('33','34','36')])
        output[typ]=dict(table=table,increments=increments,preregistered_pattern=passed,
            strongest=max(increments,key=lambda s:increments[s]['mean']))
    return output
def run():
    assert rule.plan()==sha(OUT/'late-plan.json')
    lab.EXE=H/'late.exe'
    def check():
        assert __debug__ and sha(lab.EXE)==read(OUT/'late-build.json')['digest']
        assert sha(lab.STOCK)==read(PRIOR/'checkpoint.json')['runtime']
        assert not any(k.startswith(('Q17_','RS16_','STRATA_TENSOR_OVERLAY'))for k in os.environ)
        lab.st.available()
    lab.check=check
    items=cases.new()
    with lab.st.reserve('fine')as root:
        cap=lab.experiment(root,'capture',items)
        orig=read(OUT/'new-activation.json')
        assert all(pl.scores(u)['base']==pl.scores(v)['base'] for u,v in zip(cap,orig['baseline'],strict=True))
        buf=(root/'capture/taps.bin').read_bytes()
        assert len(buf)==len(items)*pl.N*4*len(rule.DEPTH)
        modified=lab.experiment(root,'detail',items,make(buf,items))
    raw=dict(items=items,baseline=cap,interventions=modified,capture=read(root/'capture/receipt.json'),edit=read(root/'detail/receipt.json'))
    save(OUT/'fine.json',raw);summary=analyze(raw);save(OUT/'fine-results.json',summary)
    for k,v in summary.items():print(k,v['preregistered_pattern'],v['strongest'],[(i,round(q['mean'],3),q['twins_exact'])for i,q in v['increments'].items()])
if __name__=='__main__':run()
