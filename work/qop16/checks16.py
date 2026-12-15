"""Primary and follow-up receipt verification. Standard-library only and CPU safe."""
from paths16 import *
import proof16 as first,display16
def main():
    if not __debug__:raise RuntimeError('Enable python assertions')
    first.verify_core()
    plan=read(OUT/'ablation-plan.json')
    assert sha(H/'layer16.py')==plan['code']and sha(OUT/'counter-results.json')==plan['eligibility']
    follow=read(OUT/'ablation-results.json')
    assert follow['logits']['untouched']==read(OUT/'measures.json')['binding']['noop']['logits']
    items=read(OUT/'counter-inputs.json')
    assert plan['input_hash']==digest(enc(items))
    for k,info in plan['conditions'].items():
        folder=OUT/'ablation'/k
        assert sha(folder/'weights.q8')==info['digest'] and sha(folder/'binding.json')==follow['receipts'][k]['weights']
        assert follow['receipts'][k]['runtime']==read(OUT/'signal-build.json')['digest']
        assert [x['id']for x in follow['logits'][k]]==[x['id']for x in items]
    for a in ['quantity','decision']:
        for b in ['quantity','decision']:
            sub=follow['scores'][a][b]
            ix=[i for i,x in enumerate(items)if x['kind']==b]
            sym={}
            for k,t in sub['table'].items():
                yy=[first.rel(follow['logits'][k][j])for j in ix]
                delta=[y-first.rel(follow['logits']['untouched'][j])for j,y in zip(ix,yy)]
                assert t['changes']==delta and t['stats']['ranked']==sum(x>0 for x in yy)
                sym[k]=delta
            values=[x-y-z+w for x,y,z,w in zip(*[sym[a+'-'+k]for k in ['trained-add','trained-subtract','orthogonal-add','orthogonal-subtract']])]
            assert abs(sum(values)/len(values)-sub['mean'])<1.e-7
    for k in ('learning','development','probe-transfer','binding','pilots'):
        for tag,r in read(OUT/'measures.json')[k].items():
            full=H/'runs'/k/tag
            if full.is_dir():
                for file,v in r['receipt']['files'].items():assert sha(full/file)==v
    assert read(OUT/'fixed-recovery.json')['identical_replies']==64
    assert read(OUT/'partial-fixed.json')['rows'][0]['id']=='warmup'
    assert [x['reply_sha'] for x in read(OUT/'partial-fixed.json')['rows'][1:]]==[x['reply_sha']for x in read(OUT/'fixed-learned.json')['rows'][1:65]]
    assert read(OUT/'ui.json')['sha']==sha(OUT/'explorer.html')
    assert display16.render()==(OUT/'explorer.html').read_bytes()
    print('Checked all eight experimental block-24 weight edits, unchanged baseline, exact recovered prefix, and offline dashboard.')
if __name__=='__main__':main()
