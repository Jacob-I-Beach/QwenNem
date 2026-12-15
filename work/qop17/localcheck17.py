"""Reconstruct all intervention payloads in memory from original local captures. Never use the GPU."""
from paths17 import *
import activation17 as a,detail17 as detail,labels17 as labels,propagate17 as carry,readouts17 as rd
def audit(base,items,builder,edit_folder,counts):
    p=H/'runs'/base
    hashdict=read(p/'receipt.json')['hashes']
    assert sha(p/'taps.bin')==hashdict['taps.bin']
    data=(p/'taps.bin').read_bytes()
    fn=builder(data,items)
    edit=H/'runs'/edit_folder
    meta=read(edit/'receipt.json')
    digestor=hashlib.sha256()
    manifest=read(edit/'job.json')['items']
    assert digest(enc(manifest))==meta['input_hash']
    for t,r in zip(items,manifest,strict=True):
        assert t['id']==r['id']and t['messages']==r['messages']
        for (op,layer,k,b),v in zip(fn(t),r['ops'],strict=True):
            assert op==v['op'] and layer==v['block'] and k==v['tag'] and digest(b)==v['sha']
            digestor.update(b);counts[0]+=1
    assert digestor.hexdigest()==meta['hashes']['patches.bin']
    counts[1]+=len(items)
def run():
    counts=[0,0]
    for group,f in a.GROUPS.items():audit('activations/'+group,f(),a.patches,'activations/'+group+'-edit',counts)
    audit('fine/capture',a.cases.new(),detail.make,'fine/detail',counts)
    def project(b,items):
        fn=detail.make(b,items)
        keep={'all24','all34','all35','all37','all38','all39','mixer35','mixer38','ffn35','ffn38','twin35','twin38','carry35','carry38','sham35'}
        def sub(t):
            for op,k,label,data in fn(t):
                if label in keep:yield op,k,('sham'if label=='sham35'else label),data
        return sub
    audit('labels/capture',labels.make(),project,'labels/interventions',counts)
    audit('activations/new',carry.items(),lambda x,y:carry.patches(),'propagation/lagged',counts)
    assert counts[0]==10544
    checks=read(OUT/'readouts.json')
    assert rd.grade(rd.measure(rd.axes()))==checks['scores']
    assert detail.analyze(read(OUT/'fine.json'))==read(OUT/'fine-results.json')
    v=read(OUT/'propagation.json')
    assert carry.audit(v['raw'])==v['scores']
    save(OUT/'numerical-audit.json',dict(input_branches=counts[0],recipient_positions=counts[1],exact=True,review=sha(H/'localcheck17.py'),
            note='Original recorded measurement buffers were checked against their hashes. Every intervention payload was reconstructed on CPU from those buffers and the training directions, with a byte match to its recorded SHA-256. This is a local calculation check. No second GPU execution is implied.'))
    print('Reconstructed',counts)
if __name__=='__main__':run()
