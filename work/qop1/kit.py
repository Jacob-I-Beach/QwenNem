"""Export an offline-only portable reproduction. Arrays contain only anonymous synthetic router data."""
from trace_study import *
import json,shutil,zipfile,subprocess,os
def main():
    kit=HERE/'portable';kit.mkdir(exist_ok=True)
    inputs={}
    for name in ('B-draft','C-draft','new-B','new-C'):
        ids,weights,mask,meta=traces(name)
        inputs[name+'_id']=(ids%256).astype('uint8')
        inputs[name+'_sorted']=weights
        inputs[name+'_mask']=mask
    inputs['pool'],inputs['bytes'],inputs['params']=pools()
    np.savez_compressed(kit/'frozen.npz',**inputs)
    (kit/'reference.json').write_bytes((ORIG/'expert-cache-replay.json').read_bytes())
    (kit/'design.json').write_bytes((HERE/'design.json').read_bytes())
    loading="""from pathlib import Path
import numpy as np
import json
HERE=Path(__file__).resolve().parent
NE=40*256
def read(p):return json.loads(p.read_text(encoding='utf8'))
def traces(name):
    with np.load(HERE/'frozen.npz',allow_pickle=False) as q:
        return q[name+'_id'].astype(np.int32)+np.arange(40)[None,:,None]*256,q[name+'_sorted'],q[name+'_mask'],{}
def pools():
    with np.load(HERE/'frozen.npz',allow_pickle=False) as q:return q['pool'],q['bytes'],q['params']
"""
    def region(name,start,stop):
        body=(HERE/name).read_text(encoding='utf8');return body[body.index(start):body.index(stop)]
    body=loading+region('trace_study.py','def profile','def main()')+region('stress.py','def proxy','def main()')
    body+="""
def main():
    ix,sizes,params=pools()
    assert params.sum()==125829120 and sizes[:NE:256].sum()==65*1024**2
    ref=read(HERE/'reference.json')['arms']
    expect=read(HERE/'expected.json')
    for k in ('B','C'):
        a=arm(k,ref[k],ix,sizes)
        for key,expected in expect['main'][k].items():
            val=a[key]
            if key=='width_proxies':
                for field,values in expected.items():assert np.allclose(val[field],values,rtol=1e-9,atol=1e-10)
            else:assert val==expected
        extra=run(k,ix[:NE],sizes[:NE])
        assert extra==expect['stress'][k]
        print(k,a['scored_output_positions'],'positions, verified')
        for policy in ['rolling','blend','rolling_bounded','blend_bounded']:
            x=a['placement'][policy]
            print(policy,round(x['fraction']*100,2),'percent,',round(x['total_bytes']/2**30,3),'GiB')
        assert all(extra[j]['use_prior']==(j=='0') for j in extra)
    print('All replay and history checks passed.')
if __name__=='__main__':main()
"""
    (kit/'replay.py').write_text(body,encoding='utf8')
    x=read(OUT/'offline-results.json')['arms']
    for a in x.values():
        for tag in ('prior_sha256','evaluation_sha256'):del a[tag]
    save(kit/'expected.json',dict(main=x,stress=read(OUT/'history-stress.json')['arms']))
    (kit/'README.md').write_text("""# Offline replay

Run python -B replay.py with Python 3.10+ and NumPy. Tested with """+sys.version.split()[0]+""" and NumPy """+np.__version__+""". The test reads only files beside the script. The output is a placement and ranking comparison on existing synthetic traces. No new model answers or speed measurements are generated.

The four inputs represent earlier and later artificial ledger tasks, with two related cache placements. They include committed target decode rows only. Each row is a token × 40 layers × 8 selections. The id array stores within-layer IDs for cache occupancy. The separately sorted weight array stores rank weights for tail-mass analysis. Never join those two arrays by column as if they preserved an expert-weight association. A Boolean mask includes 40 main layers and the preserved draft layer. Pool IDs, encoded slot sizes and main-layer element counts are numeric. The first 64 later rows are for initialization. The final script checks exact reproduction of the reference map, historical map and rolling counts and movements, then compares each new diagnostic with expected.json.

The original project also keeps raw-data hashes, code for original trace parsing, and before/after hashes for edited roadmap documents. All source data in this portable kit are synthetic numeric records. The kit contains no weights, chat text, token sequences, API keys, personal profiles or network operations.
""",encoding='utf8')
    files=['README.md','design.json','frozen.npz','reference.json','expected.json','replay.py']
    save(kit/'sha256.json',{f:digest(kit/f) for f in files})
    with zipfile.ZipFile(OUT/'analysis-kit.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
        for f in files+['sha256.json']:z.write(kit/f,f)
    with zipfile.ZipFile(OUT/'analysis-kit.zip') as z:
        assert z.testzip() is None and set(z.namelist())==set(files+['sha256.json'])
        for f in files:assert sha256(z.read(f)).hexdigest()==read(kit/'sha256.json')[f]
    subprocess.run([sys.executable,'-B',str(kit/'replay.py')],check=True)
    print('Zip bytes',(OUT/'analysis-kit.zip').stat().st_size)
if __name__=='__main__':main()
