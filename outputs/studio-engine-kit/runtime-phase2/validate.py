"""Verify the disclosed Phase 2 measurements locally without network or model access."""
import json
from pathlib import Path
from statistics import median

base = Path(__file__).resolve().parent


def read(name):
    return json.loads((base/name).read_bytes())


def verify():
    jobs = read('jobs.json') + read('transfer.json')
    q = read('discovery.json')
    assert len(jobs) == len({j[0] for j in jobs}) == 28
    passed = []
    for name in ('final-base', 'final-dev'):
        rows = q[name]
        assert len(rows) == len(jobs)
        for row, job in zip(rows, jobs):
            assert (row['id'], row['phase']) == (job[0], job[-1])
            assert len(row['top']) <= 3 and row['ms'] > 0
            target = job[3].split('|')
            for hit in row['top']:
                host = hit['host']
                assert hit['eligible'] == any(host == d or host.endswith('.'+d) for d in target)
                for key in ('title_hits', 'visible_hits'):
                    assert set(hit[key]) <= set(job[4])
            matches = [v for v in row['top'] if v['eligible']]
            assert row['host'] == bool(matches)
            assert row['strict'] == any(x['visible_hits']==job[4] for x in matches)
            assert row['tight'] == any(x['title_hits']==job[4] for x in matches)
            if row['body']:
                assert row['body']['host'] in {x['host'] for x in matches}
                if row['body']['coverage']=='indexed_excerpt':
                    assert row['body']['origin'] in ('blocked','empty','unavailable','access_barrier')
        totals = [sum(r[key] for r in rows) for key in ('host','strict','tight')]
        totals += [sum(r['strict'] for r in rows if r['phase']=='transfer'),
                   sum((r['body'] or {}).get('focus_in_text', False) for r in rows),
                   median(r['ms'] for r in rows)]
        print(name, totals)
        assert totals == ([20,5,2,2,6,545] if name=='final-base' else [19,19,17,7,18,936])
        passed.append({r['id'] for r in rows if r['strict']})
    assert len(passed[1]-passed[0]) == 16
    assert passed[0]-passed[1] == {'planets','building'}
    c = read('checks.json')
    for name in ('generic_collision','wrong_edition','wrong_decimal','split_quote','url_path_echo','url_edition_echo'):
        assert c['baseline'][name]['link_accepted']
        assert not c['final'][name]['links']
    for name in ('title_only','http_403'):
        assert not c['final'][name]['fact_accepted']
    for name in ('real_body','real_table'):
        assert c['final'][name]['fact_accepted']
    assert c['final']['duplicate']['case_repeated']=='already_searched'
    assert c['final']['provider_loss']['status']=='providers_unavailable'
    assert sum(r['exact'] for r in c['catalog']['before'])==2
    assert sum(r['exact'] for r in c['catalog']['after'])==3
    a = c['auto']
    assert a['before-built']['read-file-image']['estimate']==117782
    assert a['after-source']==a['after-built']==a['after-bundle']
    for probe, expected in {'inline':'128k','read-file-image':'128k','resume-read-file-image':'128k',
                            'same-size-text':'256k','at-threshold':'256k','below-threshold':'128k','fixed':'64k'}.items():
        assert a['after-bundle'][probe]['applied']==expected
    live = read('live.json')
    image = live['picture']['image']
    assert image['media_chars']>1000000 and image['previous_estimate']>image['threshold']>image['revised_estimate']
    assert image['max_actual']==12999 and not image['grew'] and not image['started_256']
    assert image['encoded_shapes']==['38x25']
    assert 'red' in live['picture']['answer'].lower() and 'blue' in live['picture']['answer'].lower()
    for row in live.values():
        assert row['unchanged'] and row['total_ms']>0
        assert all(0<=r['cached']<=r['prompt'] for r in row['requests'])
        if row['task']=='geo':
            assert row['longitude_first'] and row['cited']
            assert [v['name']for v in row['trace']]==['search_sources','read_source']
            assert row['trace'][1]['position_order']
            assert [r['role']for r in row['requests']]==['main','review','main','review','main']
            assert row['restores']==[q['cached']for q in row['requests'] if q['event']==3]
            assert not row['trace'][0]['official_link']
            print(row['name'],row['total_ms'],row['requests'][-1]['prefill_ms'])
    assert len({live[k]['trace'][1]['sha256']for k in ['newOnce','newRepeat','oldOnce','oldRepeat']}) == 1
    assert live['oldOnce']['total_ms'] - live['oldRepeat']['total_ms'] == 56496
    assert live['newOnce']['total_ms'] - live['newRepeat']['total_ms'] == 55259
    assert live['newRepeat']['requests'][-1]['cached'] == 14401
    p = read('product.json')
    assert p['stalled']['results'] == sum(p['stalled']['actions'].values()) == 32
    assert p['stalled']['status'] == 'operator_stopped'
    assert len(live['restored']['trace']) == 7 and len(live['unicode']['trace']) == 5
    assert live['unicode']['total_ms'] == 103025 and live['unicode']['cited']
    assert p['readbacks']['unicode']['cited_secondary'] and p['readbacks']['unicode']['full_field_in_secondary']
    assert not p['readbacks']['unicode']['full_field_in_primary']
    assert not p['readbacks']['restored']['full_field_in_secondary']
    assert all(p['readbacks'][i]['full_field'] for i in ['standard','isolated'])
    html = (base/'index.html').read_text('utf8')
    chart = json.loads(html.split('<script id="study" type="application/json">')[1].split('</script>')[0])
    assert chart == dict(live=live,search=q,jobs=jobs)
    assert '@@' not in html
    print('Verified paired searches, 22 control cases, Auto, seven completed local turns and one stopped attempt.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Please run without -O to enable assertions.")
    verify()
