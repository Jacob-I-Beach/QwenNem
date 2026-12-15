from base9 import *
from pointer9 import skip
fixtures=[
('The approved fee is in price.csv. Consult price.csv before quoting.',True),
('Version lead. Use the chart unless annex.pdf specifies a regional value.',True),
("See corrections.md for today's substituted gate.",True),
('The applicable cap is governed by https://example.test/plan.',True),
('The temperature requirement depends on lab.txt.',True),
('For apartment collections the outside schedule overrides the default. See apartments.json.',True),
('The actual distance was recalculated per mileage.csv.',True),
('For the official quantity refer to the latest signed note.',True),
('See map.pdf for an optional color key.',False),
('The archived edition is costs.pdf. Its figures are obsolete.',False),
('Use the special rate given here. See old.pdf for background only.',False),
('For more photographs see pictures.html.',False),
('Only the signed correction is relevant. The figure here includes it.',False),
('See answer.txt for the same section.',False),
('This policy supersedes the guidance in register.md.',False),
('The old timetable was withdrawn. No other station notes apply.',False)]
def build(data):
    # Hand-labeled examples check phrasing robustness only. No inferred model scores.
    cases=[dict(text=t,dependency=answer,skipped=skip([dict(path='answer.txt',text=[t])]))for t,answer in fixtures]
    tp=sum(x['skipped']and x['dependency']for x in cases)
    fp=sum(x['skipped']and not x['dependency']for x in cases)
    decisions=[]
    for tag,r in sorted(data.items()):
        if not tag.endswith('S'):continue
        t=r['events'][0]
        for z in t['decisions']:
            if not z['attempted']:continue
            rows=[]
            for src in z['sources']:
                if src in r['files']:rows.append(dict(path=src,text=[r['files'][src]]))
                elif src.startswith('https://atlas.example.test/'):
                    doc=read(OUT/'protocol.json')['jobs'][tag[:2]]['environment']['pages'][src]
                    rows.append(dict(url=src,text=[doc['body']]))
            if not rows or len(rows)!=len(z['sources']):continue
            decisions.append(dict(id=tag,round=z['round'],skip=skip(rows),observed=z.get('reason'),s=round(z['finished']-z['at'],3)))
    return dict(analysis='Post-hoc synthetic file and bulletin packets only. One or more deferred proposals saved would change cache and possibly later agent decisions. Durations are observed components, never projected net gains. Additional phrases are hand-authored examples after freezing the detector. A failed skip incurs normal agent time. Skipping never opens a document.',cases=cases,
        true_skips=tp,false_skips=fp,missed=8-tp,observed=decisions,
        cost_of_flagged_calls_s=round(sum(x['s']for x in decisions if x['skip']),3))
if __name__=='__main__':
    x=build(read(OUT/'sessions.json'));save(OUT/'shadow.json',x)
    print({k:v for k,v in x.items()if k not in ('cases','analysis')})
