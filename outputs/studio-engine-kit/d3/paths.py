"""Follow the same examples from the first-order prediction to the served Q8 weights."""
import math,statistics
import course
def compare(teacher,steps,native,replay,score):
    rows=teacher['rows'];token=course.TOKEN
    assert len(rows)==32
    assert set(replay)=={'base','single-factor','single-quantized','varied-factor','varied-quantized'}
    for arr in replay.values():
        assert [r['id']for r in arr]==[x['id']for x in rows]
        for r in arr:
            assert all(math.isfinite(r[k])for k in ('gap','log_odds')) and r['log_odds']<=r['gap']+1.e-5
            if abs(r['gap'])>1.e-6:assert (r['gap']>0)==(r['top']==token)
    assert max(abs(x['log_odds']-y)for x,y in zip(replay['base'],score['score'],strict=True))<.0001
    def group(indices,decisions):
        labels=[rows[i]['required']for i in indices]
        assert len(decisions)==len(labels)
        return dict(n=len(indices),right=sum(i==j for i,j in zip(labels,decisions)),needed=sum(labels),hits=sum(i and j for i,j in zip(labels,decisions)),extra=sum(not i and j for i,j in zip(labels,decisions)))
    result={}
    for arm in ('single','varied'):
        step=steps[arm];indices=step['indices']
        before=[v['log_odds']for v in replay['base']]
        full=[v['log_odds']for v in replay[arm+'-factor']]
        exported=[v['log_odds']for v in replay[arm+'-quantized']]
        d1=[full[i]-before[i]for i in indices];d2=[exported[i]-before[i]for i in indices]
        loss=lambda prediction:round(statistics.mean(abs(full[i]-y)for i,y in zip(indices,prediction,strict=True)),6)
        signals=dict(initial=step['initial'],predicted=step['estimated'],nonlinear=[full[i]for i in indices],q8=[exported[i]for i in indices])
        decisions={key:group(indices,[s>0 for s in seq])for key,seq in signals.items()}
        nodes={'original-graph':replay['base'],'factor':replay[arm+'-factor'],'rounded':replay[arm+'-quantized']}
        classes={key:[r['top']==token for r in seq]for key,seq in nodes.items()}
        for tag in ('original',arm):
            classes['native-'+tag]=[r['positions'][0][3]==token for r in native[tag]]
        top={key:group(indices,[v[i]for i in indices])for key,v in classes.items()}
        match=lambda a,b:sum(x==y for x,y in zip(classes[a],classes[b],strict=True))
        result[arm]=dict(odds=decisions,openers=top,factor_prediction_mae=loss(step['estimated']),
             rounding_mae=loss(signals['q8']),mean_pre=round(statistics.mean(map(abs,d1)),5),mean_post=round(statistics.mean(map(abs,d2)),5),
             same_direction=sum(a*b>0 for a,b in zip(d1,d2)),rounded_vs_native=match('rounded','native-'+arm),
             before_vs_native=match('original-graph','native-original'),factor_vs_rounded=match('factor','rounded'))
    return result
