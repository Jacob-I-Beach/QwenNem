"""Equivalent-sized input correction. No large token-ID to text round trip."""
from stock12 import *
import bench12 as b,campaign12
def make(z):
    call=z['call']
    def count(s):return len(call('/tokenize',dict(content=s,add_special=False),timeout=100)['tokens'])
    probe='Count the number of days in one week.'
    warm=call('/v1/chat/completions',dict(reply(full(probe),4),stream=False),timeout=160)
    overhead=warm['usage']['prompt_tokens']-count(probe)
    print('Template tokens',overhead,now(),flush=True)
    text=gzip.decompress((APP/'benchmark-input-128k.txt.gz').read_bytes()).decode()
    assert digest(text.encode())==read(APP/'benchmark-results.json')['prompt_sha256']
    original=doc.documents().splitlines()
    documents={131072:text}
    positions={}
    for size in (4096,32768):
        marks=['Signed clearance for Copper Quay: the drainage inspection was cleared under code EMBER-714.',
               'Signed clearance for Linden Ridge: the bridge survey was cleared under code TULIP-528.',
               'Signed clearance for Hawthorn Pier: the emergency lighting test was cleared under code KITE-963.']
        def compose(n,pad):
            cut=[0,round(.055*n),round(.505*n),round(.955*n),n]
            raw=['Notebook:']
            for j in range(4):
                raw.extend(original[cut[j]:cut[j+1]])
                if j<3:raw.append(marks[j])
            return '\n'.join(raw)+'\nIndex checks:'+' ok'*pad+'\n\n'+doc.QUESTION
        count_rows=round(size/49)
        for _ in range(8):
            diff=size-overhead-count(compose(count_rows,0))
            if 16<=diff<=340:break
            count_rows=max(8,count_rows+round((diff-150)/48))
        assert 0<=diff<400
        pad=diff
        for _ in range(4):
            msg=compose(count_rows,pad);shift=size-overhead-count(msg)
            if shift==0:break
            pad+=shift
        assert shift==0 and pad>=0
        documents[size]=msg
        positions[str(size)]=dict(rows=count_rows,padding=pad,fractions=[round(count(msg[:msg.index(m)])/size,5)for m in marks])
        print('Prepared',size,positions[str(size)],now(),flush=True)
    manifest={}
    for size,msg in documents.items():
        (ROOT_BENCH/(str(size)+'.txt.gz')).write_bytes(gzip.compress(msg.encode(),mtime=0))
        manifest[str(size)]=dict(text=digest(msg.encode()),tokens=size)
    freeze(OUT/'input-control.json',dict(items=manifest,source=sha(APP/'benchmark_128k.py'),overhead=overhead,location=positions,method='Whole synthetic lines with token count verified at submission. Original 131072-token document preserved.'))
    return documents
def use():
    b.prepare=make
    freeze(OUT/'input-revision.json',dict(original=sha(OUT/'backend-design.json'),source=sha(H/'preparation12.py'),reason='The initial exact-length preparation timed out at the large CPU detokenization step. No scored GPU request ran under that input builder. Switched to complete synthetic document lines with the same three embedded signed records and adjusted padding. Verify the prompt count, document hash and actual serving settings.'))
if __name__=='__main__':
    use();campaign12.run(sys.argv[1],sys.argv[2:])
