"""Paired cost sensitivity, priced against identical jobs. No new model calls."""
from base import *
import items,statistics
def analyze(data):
    cost={a:{k:data[k+a]['wall_s']for k in items.JOBS}for a in 'APE'}
    output={}
    for a in 'APE':
        group={}
        for subset,ids in [('write',('02','04','06','10','12','16')),('others',[k for k in items.JOBS if k not in ('02','04','06','10','12','16')]),('excl_repair',[k for k in items.JOBS if k!='04']),('excl_code_family',[k for k in items.JOBS if k not in ('03','04')]),('excl_first_family',[k for k in items.JOBS if k not in ('09','10')])]:
            group[subset]=dict(n=len(ids),seconds=round(sum(cost[a][k]for k in ids),4),calls=sum(len(data[k+a]['calls'])for k in ids))
        delta=[cost[a][k]-cost['A'][k]for k in items.JOBS]
        group['faster_jobs']=sum(d<0 for d in delta)
        group['median_paired_delta_s']=round(statistics.median(delta),4)
        diff=[sum(cost[a][k]-cost['A'][k]for k in items.JOBS if k not in f)for f in items.GROUPS]
        group['exclude_one_family_delta_s']=[round(d,4)for d in diff]
        group['faster_pairs']=sum(sum(cost[a][k]-cost['A'][k]for k in f)<0 for f in items.GROUPS)
        group['total_prefill_s']=round(sum(c['engine']['prefill_ms']for k in items.JOBS for c in data[k+a]['calls'])/1000,4)
        group['total_decode_s']=round(sum(c['engine']['decode_ms']for k in items.JOBS for c in data[k+a]['calls'])/1000,4)
        output[a]=group
    d=data[items.order()[0]]['calls'][0]['engine']
    return dict(by_arm=output,first_request=d,scope='Retrospective cost sensitivity only. Negative paired changes favor the candidate. Family deletions use the order in the input manifest. No substitution of trials. File changes comprise 02, 04, 06, 10, 12 and 16.')
if __name__=='__main__':
    result=analyze(read(OUT/'sessions.json'))
    print(result)
    save(OUT/'costs.json',result)
