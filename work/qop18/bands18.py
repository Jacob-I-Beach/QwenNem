from paths18 import *
from statistics import fmean,median
import scale18 as sc
def band(data):
    mean=lambda f:fmean(f(y,v)for y,v in data)
    return dict(n=len(data),drift=mean(lambda y,v:v['result']['drift']),abs_change=mean(lambda y,v:abs(y['base']['margin']-v['result']['margin'])),
       median_rms=median(v['result']['drift'] for y,v in data),small=sum(v['result']['drift']<1e-4 for y,v in data),
       decisions=sum(y['base']['top']!=v['result']['top']for y,v in data),change_route=sum(bool(v['changes'])for y,v in data))
def calc():
    out={}
    for k in ['cal','rep']+sc.SCHEDULE:
        y=read(OUT/(k+'.json'))['data'];byid={a['id']:a for a in y}
        samples=[byid[t['id']]for t in sc.items(k)]
        rows=[(a,b) for a in samples for b in a['rows']if b['rank']!=8]
        filtered=lambda i,j:band([(a,b)for a,b in rows if i<=b['layer']<=j])
        out[k]=dict(bands=[filtered(i,i+9)for i in range(0,40,10)],layer=[filtered(i,i)for i in range(40)],
           tasks=[dict(id=a['id'],top_id=a['base']['top'],gap=a['base']['lead'],margin=a['base']['margin'],
              **band([(a,b)for b in a['rows'] if b['rank']!=8]))for a in samples])
    return out
if __name__=='__main__':save(OUT/'grouping-depth.json',calc())
