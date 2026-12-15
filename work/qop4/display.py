"""Create a self-contained local explorer from published evidence."""
from tasks import *
import grade
from route import ROUTES
def build():
    calls=read(OUT/'requests.json')
    records=read(OUT/'deliveries.json')
    extra=OUT/'format/policies.json'
    if extra.is_file():records.extend(read(extra)['routes'])
    cases={}
    for k,t in JOBS.items():
        if t['cohort']!='fresh':continue
        rows=[r for r in calls if r['key']==k and r['mode'] in ('draft','fix','redo')]
        routes={r['policy']:{key:r[key]for key in ['success','elapsed','tokens','delivered','decision','artifact']}for r in records if r['key']==k}
        assert set(routes)==set(ROUTES+(['G8','C8'] if extra.is_file()else []))
        cases[k]=dict(domain=t['domain'],prompt=question(t),reference=grade.REFERENCE[k],
          check=next(x['check']for x in rows if x['mode']=='draft'),routes=routes,attempts=[{v:r[v]for v in ['answer','mode','k','wall_s','finish','check']}for r in rows])
    f=OUT/'format/results.json'
    data=dict(keys=list(cases),cases=cases,format=read(f)['fresh'] if f.is_file() else None,extra=extra.is_file())
    html=(HERE/'view.html').read_text(encoding='utf8').replace('__DATA__',compact(data).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026'))
    (OUT/'explorer.html').write_text(html,encoding='utf8')
if __name__=='__main__':build()
