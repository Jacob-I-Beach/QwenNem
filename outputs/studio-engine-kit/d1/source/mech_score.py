"""Controlled comparisons use the same rendered prefix length and opposite answers."""
import json,hashlib,math,statistics
from pathlib import Path
from collections import defaultdict,Counter
from focus import design,locked
import numpy as np
ROOT=Path(__file__).resolve().parent
def lines(path):return [json.loads(x)for x in path.read_bytes().splitlines()if x.strip()]
def save(path,v):path.write_bytes((json.dumps(v,indent=2,allow_nan=False)+'\n').encode())
def read(path):return json.loads(path.read_bytes())
def pref(x):return 1 if x[0]>x[1]else (2 if x[0]<x[1]else 0)
def report(main):
    src=ROOT/main
    base=lines(src/'tapped/index.jsonl')
    original=lines(src/'untapped/index.jsonl')
    assert len(base)==len(original)==100 and all(orig=={k:r[k]for k in orig}for orig,r in zip(original,base))
    readings={};diffs=[];offset=0;starts=[]
    for r,c in zip(base,design()):
        assert r['id']==c['id']
        starts.append(offset);offset+=len(r['tokens'])
        readings[r['id']]=dict(**c,length=len(r['tokens']),pair=r['pair'],top=r['top'][0],
            correct=pref(r['pair'])==c['expected'],direct=r['top'][0]==c['expected']+15)
    layers={}
    for il in range(40):
        block=np.memmap(src/f'tapped/x{il}.f32',mode='r',dtype='<f4').reshape(-1,8192)
        if il in locked()['blocks']:
            v=block[[a+len(row['tokens'])-1 for a,row in zip(starts,base)]]
        else:v=block[:96]
        d=(v[1::2]-v[::2]).astype('float64')
        scale=.5*(np.linalg.norm(v[::2],axis=1)+np.linalg.norm(v[1::2],axis=1))
        rel=np.linalg.norm(d,axis=1)/scale
        # Comparing the cue-change vector when answer choices are reversed.
        # Repeated semantic direction survives label order; reversing direction
        # suggests that the vector increasingly depends on the output label.
        sim=np.sum(d[::2]*d[1::2],axis=1)/(np.linalg.norm(d[::2],axis=1)*np.linalg.norm(d[1::2],axis=1)+1e-20)
        layers[str(il)]={domain:dict(distance=float(np.median(rel[i*16:i*16+16])),alignment=float(np.median(sim[i*8:i*8+8])))for i,domain in enumerate(('group','weight','source'))}
        del block
    outcomes=[]
    for j in range(0,96,2):
        a,b=base[j:j+2]
        dif=[i for i,(p,q)in enumerate(zip(a['tokens'],b['tokens']))if p!=q]
        outcomes.append(dict(key=a['id'][:-1],same_length=len(a['tokens'])==len(b['tokens']),changes=dif,correct_both=all(readings[x['id']]['correct']for x in (a,b)),switch=pref(a['pair'])!=pref(b['pair'])))
    swaps=[]
    for row in lines(src/'swaps/index.jsonl'):
        name,layer,part=row['id'].split('-')
        target=readings[name]
        donor=readings[name[:-1]+str(1-int(name[-1]))]
        sign=1 if target['expected']==1 else -1
        gap=lambda v:sign*(v[0]-v[1])
        m=gap(target['pair']);b=gap(donor['pair']);v=gap(row['pair'])
        swaps.append(dict(name=name,domain=target['domain'],layer=int(layer),part=part,pair=row['pair'],before=m,after=v,donor=b,change=v-m,
             flip=pref(row['pair'])!=pref(target['pair']),donor_switch=(pref(target['pair'])!=pref(donor['pair'])),donor_match=pref(row['pair'])==pref(donor['pair'])))
    clean=sum(t['part']=='same'and t['after']==t['before']for t in swaps)
    positive=sum(t['part']=='opposite'and t['after']==t['donor']for t in swaps)
    print('controls',clean,positive,len(swaps)//5)
    print('pairs',Counter((k['domain'],k['correct']) for k in readings.values()))
    print('responses',Counter((k['domain'],k['direct'])for k in readings.values()))
    print('pairs move',Counter((k['key'][:-2],k['switch'])for k in outcomes))
    for layer in locked()['test_at']:
        print('layer',layer,[(p,sum(t['flip']for t in swaps if t['layer']==layer and t['part']==p))for p in locked()['interventions']])
    result=dict(control_equal=clean,donor_equal=positive,expected=len(swaps)//5,control_graph_logits=True,items=list(readings.values()),pairing=outcomes,layers=layers,swaps=swaps,
       receipts=[read(src/x/'receipt.json')for x in ('untapped','tapped','swaps')],excluded=read(src/'swap-spec.json')['excluded'])
    save(ROOT/'mechanism.json',result)
if __name__=='__main__':
    import sys
    report(sys.argv[1])
