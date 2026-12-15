"""Count GPU activity using interval unions. No instruction-level counter or host inference."""
from base12 import *
import struct,collections,math
def group(name):
    if name.startswith('copy:'):return name
    if name=='memset':return 'memset'
    if name.startswith(('gemmi_','gemmis_','gemmim_','gemmiq_')):return 'integer GEMM'
    if name=='gemm_splitk_sum':return 'reduction'
    if name.startswith(('gemm_','gemms_','gemmm_')):return 'floating GEMM path'
    if name.startswith(('gemv','matvec','mmv')):return 'matrix-vector'
    if 'attn'in name or 'flash_'in name:return 'attention'
    if 'delta'in name or 'gdn'in name or 'conv'in name:return 'recurrence'
    if 'moe'in name or 'expert'in name or 'router'in name or 'topk'in name:return 'routing'
    if 'q8'in name or 'quant'in name or 'to_f16'in name:return 'conversion'
    return 'other'
def union(xs):
    acc=0;l=-1
    for lo,hi in xs:
        if hi>l:acc+=hi-max(lo,l);l=hi
    return acc
def parse(folder,record):
    meta=record['marks'];prefix=folder/('session-%03d'%record['index'])
    lo=meta.get('generation',meta['start'])['timestamp'];hi=meta['end']['timestamp']
    names={int(line.split('\t')[0]):line.split('\t')[1]for line in prefix.with_suffix('.tsv').read_text(encoding='utf8').splitlines()}
    b=prefix.with_suffix('.bin').read_bytes()
    assert len(b)%32==0 and len(b)//32==meta['end']['records']
    views=sorted([(max(start,lo),min(end,hi),size,key,stream)for start,end,size,key,stream in struct.iter_unpack('<QQQII',b)if end>lo and start<hi and end>start])
    if not views:return dict(valid=False,reason='No complete GPU intervals for the measurement window')
    types={k:group(s)for k,s in names.items()}
    def agg(rows):
        return dict(n=len(rows),device_sum_ms=round(sum(b-a for a,b,_,_,_ in rows)*1e-6,5),union_ms=round(union((a,b)for a,b,_,_,_ in rows)*1e-6,5),
                    mib=round(sum(s for _,_,s,_,_ in rows)/2**20,3))
    counts=collections.defaultdict(list);families=collections.defaultdict(list);compute=[];transfers=[]
    for item in views:
        nm=item[3];label=types[nm];counts[names[nm]].append(item);families[label].append(item)
        if label.startswith('copy:')or label=='memset':transfers.append(item)
        else:compute.append(item)
    alltime=agg(views);kerns=agg(compute);copies=agg(transfers)
    span=round((hi-lo)*1e-6,5)
    result=dict(tag=record['tag'],index=record['index'],raw_sha=digest(b),names_sha=sha(prefix.with_suffix('.tsv')),start=lo,end=hi,
        dropped=meta['end']['dropped'],invalid=meta['end']['bad'],n_streams=len(set(t[4]for t in views)),window_ms=span,
        scope='after first visible text marker'if 'generation'in meta else 'request plus activity start and flush',
        all=alltime,kernels=kerns,transfers=copies,overlap_ms=round(copies['union_ms']+kerns['union_ms']-alltime['union_ms'],5),
        copies_only_ms=round(alltime['union_ms']-kerns['union_ms'],5),no_traced_gpu_ms=round(span-alltime['union_ms'],5),
        by_group={g:agg(rows)for g,rows in families.items()},by_name={g:agg(rows)for g,rows in counts.items()})
    result['valid']=bool(result['dropped']==0 and result['invalid']==0 and compute and span>0 and alltime['union_ms']<=span)
    return result
def run(folder):
    for p in sorted(folder.glob('*.json')):
        if p.name in ('usage.json','config.json','mcp.json') or p.name.endswith(('.trace.json','-samples.json')):continue
        r=read(p)
        if not isinstance(r,dict)or not r.get('marks'):continue
        path=folder/(r['tag']+'.trace.json')
        if path.exists():continue
        result=parse(folder,r);save(path,result)
        print(folder.name,r['tag'],result['valid'],result.get('dropped'),result.get('all'),flush=True)
if __name__=='__main__':
    assert union([(1,5),(3,7),(4,5),(7,10),(12,16)])==13
    for rel in sys.argv[1:]:run(H/'measure'/rel)
