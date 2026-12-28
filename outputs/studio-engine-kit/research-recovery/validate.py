"""Verify the local aggregates offline. Does not use a model, browser or personal files."""
import json
from pathlib import Path
home=Path(__file__).resolve().parent
def read(name):
    return json.loads((home/(name+'.json')).read_bytes())
def verify():
    t=read('timing')
    assert len(t['aggregate'])==2
    for row in t['aggregate']:
        assert row['prefill_ms']+row['decode_ms']+row['other_model_ms']==row['call_ms']
        assert row['distinct_tool_ms']+row['handoff_ms']==row['tool_window_ms']
        assert row['call_ms']+row['tool_window_ms']+row['other_ms']==row['elapsed_ms']
        assert row['cached']<=row['sum_input']
    c=t['compression']
    assert c['context']-c['summary_reserve']-c['automatic_buffer']==32536<c['estimated_input']
    assert c['estimated_input'] < c['context']-c['summary_reserve']-c['hard_buffer']
    assert sum(r['ms']for r in t['late'])==371317
    print('Engine decode on the two last requests', [round(1000*r['output']/r['ms'],2)for r in t['late']])
    rows=read('reading')
    assert len(rows)==9 and all(r['returned_rows']==r['original_rows']for r in rows)
    assert rows[0]['figure']
    assert len([row for row in rows if row['structured_data']])>=2
    sums=[sum(r[k]for r in rows)for k in ['prior','withdrawn','candidate']]
    assert sums==[20108,15433,18965],sums
    print('Original, withdrawn, retained payload totals',sums)
    plan=read('plan')
    assert not plan['scheduled'] and plan['cpu_cases']==320 and plan['cpu_values']==90368
    assert plan['local']==65536 and plan['total_positions']==1048576
    step=plan['calibration']
    assert (step['return_file']-step['probe'])//(12288-4096)-4==step['delta_per_position']==17408
    for e in step['examples']:
        assert (e['positions']-65536)*17408/(1024**2)==e['increment_over_64_mib']
    for f in plan['fixtures']:
        assert f['target']<=f['base']<f['revised']
        assert f['revised']+f['limit']<f['positions']<=plan['total_positions']
    print('CPU-only prompt lengths',[(r['base'],r['revised']) for r in plan['fixtures']])
    app=read('checks')
    assert app['window']=='idle' and app['session_isolated'] and app['view']==[5400,3600]
    assert app['endpoint']==[401,404,403,200]
    assert app['gpu_trials']==0 and app['production_engine_unchanged']
    chart=(home/'index.html').read_text('utf-8').split('const study=',1)[1].split(';\nconst byId=',1)[0]
    assert json.loads(chart)==dict(timing=t,reading=rows,plan=plan)
    print('Verified sums, boundaries and reported CPU controls')
if __name__=='__main__':verify()
