"""Offline checks of exported measurements. Standard library only, no GPU and no network."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent

def read(n):
    return json.loads((ROOT / n).read_bytes())

def main():
    evidence = read('engines.json')
    conditions = {c['target']: c for c in evidence['cases']}
    assert set(conditions) == {8192,24576,59500,131072}
    source = {v['tag']: v for v in evidence['runs']}
    assert len(source) == len(evidence['runs'])
    assert {'stock8','stockWarm8','rebuild8','shared8','calib8','joint8','joint24','stock24','stock59','stock131'} <= set(source)
    totals = [0,0]
    for tag, v in source.items():
        c = conditions[v['target']]
        assert c['limit'] == v['capacity'] and v['load_s'] > 0
        assert v['engine'] == ('988b371222d5530d61d4d418fb4cc0e5291fb196e538676a624879e2be5d7f1e'
                                if v['variant']=='installed' else
                                '8be35ed2da0b0fed14753a945d7f636a5798473de82cd6c728b305d228557b7b')
        regular = [t for t in v['trials'] if t['cap']==1536]
        if not tag.startswith('retry'):
            assert [t['version']for t in regular] == [0,1]
            assert not any(t['reuse']for t in regular)
        else:
            assert not regular
        for t in v['trials']:
            expected = c['work'][t['version']]
            assert t['rendered']==expected['input_tokens']
            assert t['rendered'] + t['cap'] <= v['capacity']
            assert 0 <= t['reuse'] <= t['rendered']
            assert 0 < t['generated'] <= t['cap']
            assert t['stop'] in ('stop','length')
            assert t['wall_s'] >= t['read_s'] + t['generation_s'] - 0.1
            answer=t['result'] or ''
            assert t['strict'] == (answer.replace(' ','')==expected['expect'])
            destination,number,unknown=expected['expect'].split(',')
            pattern=rf'{destination}\s*,\s*{number}(?: +cartons)?\s*,\s*{unknown}'
            assert t['delivered'] == bool(re.fullmatch(pattern,answer.strip(),re.I))
            if t['cap']!=1536:
                original=source['stock'+{8192:'8',24576:'24',59500:'59',131072:'131'}[v['target']]]
                assert original['trials'][t['version']]['stop']=='length'
            totals[int(t['cap']!=1536)] += 1
    assert totals[0]==20
    memory=read('allocation.json')
    assert [r['temporary_rows'] for r in memory] == [2048,1024,512]
    assert [sum(r['observed_slots']) for r in memory] == [0,144,251]
    assert all(not r['completed'] for r in memory)
    assert [r['rebuild_ok'] for r in memory] == [False,True,True]
    app=read('application.json')
    assert app['picture_check']['natural_pixels']==[5400,3600]
    assert app['asset_scan'][1]['files_read']==0
    assert app['review']['first_manual']==6
    assert min(app['review']['first_helper_compute_s'])>app['review']['first_limit_s']
    assert app['link_only']['after_exact'] and not app['link_only']['before_exact']
    assert all(t['delivered'] for t in source['stock131']['trials'])
    assert sum(t['strict']for t in source['stock131']['trials'])==1
    report = read('research.json')
    for side in ('original','rerun'):
        assert len(report[side])>=2
        for t in report[side]:
            assert t['sum_input']>=t['cached']>=0
            assert t['elapsed_ms'] == sum(t[k] for k in ('prefill_ms','decode_ms','other_model_ms','distinct_tool_ms','handoff_ms','other_ms'))
            assert t['rounds']>0 and t['output']>0
    assert sum(t['elapsed_ms']for t in report['original']) == 1259038
    html = (ROOT/'index.html').read_text('utf-8')
    match = re.search(r'const info=(.+), study=(.+);',html)
    assert match and json.loads(match[1])==evidence and json.loads(match[2])==report
    assert all((ROOT/x).is_file() for x in re.findall(r'href="\./([^"]+)"',html))
    assert '@@' not in html and '<script src' not in html
    print('Verified', totals[0], 'primary requests and', totals[1], 'diagnostic retries, both turn clocks and the embedded data.')

if __name__ == '__main__':
    main()
