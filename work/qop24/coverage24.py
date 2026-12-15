"""CPU-only check of expert-use inference on synthetic, previously observed greedy decode data."""
from base24 import *
import struct
def ids(path):
    value=path.read_bytes()
    assert len(value)%2880==0
    rows=[];limit=read(path.parent/"commit.json")["count"]
    for j in range(len(value)//2880):
        row=[]
        for layer in range(40):
            base=(j*40+layer)*72
            step,il,k=struct.unpack_from('<IHH',value,base);assert il==layer and k==8 and step==j+1
            entry=[struct.unpack_from('<HBBf',value,base+8+8*i)for i in range(8)]
            assert len({i for i,_,_,_ in entry})==8 and all(i<256 and math.isfinite(w) for i,_,_,w in entry)
            row.extend(256*layer+i for i,_,_,_ in entry)
        if step<limit:rows.append(row)
    assert len(rows)==limit-1
    return rows
def run():
    src=H.parent/'qop2/runs/primary/shadow-0/observations'
    refs={};counts={}
    for f in sorted(src.glob('*-1/routes.bin')):
        other=f.parent.with_name(f.parent.name[:-1]+'2')/'routes.bin'
        assert sha(f)==sha(other)
        x=ids(f);k=f.parent.name.split('-')[1]
        refs[k]=dict(sha256=sha(f),steps=len(x),hash_match=True)
        counts[k]=collections.Counter(a for row in x for a in row)
        refs[k]['active_ids']=sorted(counts[k])
    universe=40*256
    total=sum(counts.values(),collections.Counter());steps=sum(v['steps']for v in refs.values())
    assert len(counts)==10 and sum(total.values())==320*steps
    # Split on tasks, never count a deterministic repeat twice.
    changes=[]
    for left in itertools.combinations(sorted(counts),5):
        right=sorted(set(counts)-set(left))
        A=set().union(*(counts[q].keys()for q in left))
        B=set().union(*(counts[q].keys()for q in right))
        changes.append(dict(left=list(left),zero=universe-len(A),later=len(B-A),fraction=len(B-A)/max(1,universe-len(A))))
    t=read(O/'Qwen4-divergence-study/tensor-atlas.json')['rows']
    dims=[x for x in t if x['scope']=='trunk block' and x['storage_family'] in ('ffn_down_exps.weight','ffn_up_exps.weight','ffn_gate_exps.weight')]
    assert len(dims)==120 and all(sorted(x['shape_gguf'])==[256,512,2048]for x in dims)
    flat=[v['fraction']for v in changes]
    stats=dict(tasks=len(counts),decode_positions=steps,unique_layer_experts=len(total),unseen=universe-len(total),universe=universe,unseen_on_one_or_more_tasks=sum(n<10 for n in (sum(j in c for c in counts.values())for j in range(universe))),
        sub_splits=len(changes),median_reappearing=statistics.median(flat),range=[min(flat),max(flat)],single_step_expert_parameters=sum(x['elements']for x in dims)//256,
        iid_zero_if_one_per_thousand=.999**steps)
    save(OUT/'coverage.json',dict(summary=stats,profiles=refs,splits=changes,counts=[total.get(j,0)for j in range(universe)],
        purpose='A slot is a layer and expert ID in these 40 blocks. Ten previously instrumented synthetic tasks, one no-draft observation each. For each five-task subset count identities unseen there that fire at least once in the other five. Overlapping subsets are descriptive. The independent-trials illustration is not a fitted probability. These measurements are too small and too correlated to classify experts as redundant, unhealthy, or replaceable. No prefill coverage.'))
    print(stats)
if __name__=='__main__':run()
