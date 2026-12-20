"""Check the offline inference study. Uses no personal data or native executable."""
from pathlib import Path
import json, hashlib, re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from narrow import extract
from fixtures import rebuild
from function_check import versions

HERE=Path(__file__).resolve().parent
def verify():
    if not __debug__:raise RuntimeError("Run Python without -O")
    obj=json.loads((HERE/'measurements.json').read_bytes())
    generated=rebuild()
    assert set(generated)==set(obj['archives'])
    for f,prompt in generated.items():
        assert hashlib.sha256(prompt.encode()).hexdigest()==obj['archives'][f]
    seen=set()
    for row in obj['rows']:
        k=row['name']
        assert k not in seen
        seen.add(k)
        assert row['settings']['history']==4096
        if 'paired'in row:
            assert len(row['paired'])==16
            assert {(r['pair'],r['side'])for r in row['paired']}=={(i,j) for i in range(1,9)for j in [0,1]}
            for r in row['paired']:
                simple=r['visible'].strip().strip(chr(96)+'* .')
                assert r['literal']==(str(r['key'])==simple)
            print(k,'normalized exact',sum(r['literal']for r in row['paired']),'/ 16')
            continue
        receipt=row['receipts']
        for tag,r in receipt.items():
            if 'failed'in r:continue
            assert r['seconds']>=0 and 0<=r['reused']<=r['input']
            if tag=='coding':
                assert versions(r['reply'])==r['tests'] and all(r['tests']),k
            if tag=='packet':
                v=r['selection']
                packet,m=extract(generated[v['source']])
                assert hashlib.sha256(packet.encode()).hexdigest()==v['packet_sha256']
                assert m['selected_lines']==v['selected_lines']
                assert m['separate_notice_retained']==v['separate_notice_retained']
            if tag in ['screen','join','concert']:
                target=16384 if tag=='screen' else row['settings']['limit']-4096
                assert r['input']==target
                assert r['first']<=r['seconds']
                assert r['reused']<=49
                assert r['evaluated']+r['reused']==target
        if 'join'in receipt:
            r=receipt['join']
            t=receipt['join-warm']
            u=receipt['join-undo']
            assert r['input'] in [131072,262144]
            first=r['reply'][:470].upper()
            cols=[item in first for item in ['CORMORANT-783','OPAL-42','69','RA-592']]
            assert cols==r['fields_present'][:4]
            warm=t['reply'].strip().strip('*')=='65'
            undo=all(item in u['reply'] for item in ['RA-592','OPAL-42','69'])
            print(k,'reading',r['first'],'tokens/s',r['pp'],r['tg'],'fields',sum(r['fields_present']),'follow-ups',warm,undo,'total',round(r['seconds']+t['seconds']+u['seconds'],3))
        if 'concert'in receipt:
            for e in ['concert','hold','confirm']:
                assert receipt[e]['finish']=='stop',(k,e)
            print(k,'concert total',round(sum(receipt[t]['seconds'] for t in ['concert','hold','confirm']),3))
    print(len(seen),'runs with recorded outputs')
if __name__=='__main__':verify()
