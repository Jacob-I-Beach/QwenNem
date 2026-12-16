"""Commit native development selection before any fresh project results."""
from base26 import *
import native26 as n
def binding(tag):
    if tag=='base':return None
    loc=H/'variants'/tag/'binding.json';meta=read(OUT/'exports'/(tag+'.json'))
    assert sha(loc)==meta['binding']and sha(loc.parent/'weights.q8')==meta['digest']
    return loc
def seal():
    freeze(OUT/'selection-plan.json',dict(algorithm=sha(H/'fit26.py'),evaluation=sha(H/'choose26.py'),native=sha(H/'native26.py'),
        primary=sha(OUT/'plan.json'),order=['noop','light','r2','reflect'],selection='Among light (0.45) and full (1.0), prioritize paired development decisions correct on both sides, then total correct, then mean logistic loss, then light. The reflected perturbation is a full-scale direction control, not eligible. Confirm the unedited native reader with a byte-identical overlay. This is a learning screen. A rise here cannot qualify a daily release.',
        score='For call vs stop, grade whether the top token is tool_call. A negative allows any other opening token. Inside a tool name, require the exact top token at the divergence. None of these counts as a solved project.'))
def count(records,rows):
    trial=[]
    for x,y in zip(records,rows,strict=True):
        assert x['id']==y['id']
        scores=dict(zip(x['ids'],x['scores']));w=x['labels'][0]
        direction=1
        if y['objective']=='call':
            w=248058;direction=1 if y['positive']else -1
        gap=direction*(scores[w]-max(val for i,val in scores.items()if i!=w))
        success=(x['best']==w)==(direction==1)
        trial.append(dict(pair=y['pair'],ok=success,margin=gap,family=y['family'],id=y['id']))
    def group(a):
        keys=set(u['pair']for u in a)
        return dict(right=sum(z['ok']for z in a),n=len(a),pairs=sum(all(z['ok']for z in a if z['pair']==g)for g in keys),loss=statistics.mean(math.log1p(math.exp(-z['margin']))for z in a))
    return dict(group(trial),families={k:group([t for t in trial if t['family']==k])for k in sorted(set(x['family'] for x in trial))},trial=trial)
def validate():
    seal()
    base=read(OUT/'dev-capture.json')['logits']
    dev=read(OUT/'learning.json')['dev']
    log={'base':dict(score=count(base,dev))}
    for tag in read(OUT/'selection-plan.json')['order']:binding(tag)
    with n.st.reserve('development')as root:
        for tag in read(OUT/'selection-plan.json')['order']:
            path=n.capture(root,tag,dev,overlay=binding(tag));rows=n.lab16.load(path)
            if tag=='noop':assert base==rows
            score=count(rows,dev)
            log[tag]=dict(score=score,logits=rows,receipt=read(path/'receipt.json'))
            print('actual',tag,score['right'],score['pairs'],score['loss'],flush=True)
            save(OUT/'development.json',log)
    def quality(t):
        a=log[t]['score'];return a['pairs'],a['right'],-a['loss']
    pick=max(['light','r2'],key=quality)
    freeze(OUT/'selection.json',dict(chosen=pick,dev=sha(OUT/'development.json'),plan=sha(OUT/'selection-plan.json'),fit=sha(OUT/'fit.json'),
        controls_equal=True,weights=sha(binding(pick).parent/'weights.q8')))
    print('Chosen',pick,flush=True)
if __name__=='__main__':
    seal()
    if '--live'in sys.argv:validate()
