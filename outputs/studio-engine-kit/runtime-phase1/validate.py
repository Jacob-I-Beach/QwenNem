"""Verify disclosed RT1 data offline. Python 3.10+, no packages or model needed."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent


def read(name):
    return json.loads((root / name).read_bytes())


def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()


def names(rows):
    return [a['action'] for a in rows]


def first_return(row):
    r = row['requests']
    idx = next(i for i, q in enumerate(r) if q['role'] == 'review')
    before, after = r[idx], r[idx + 1]
    assert after['role'] == 'main'
    return (after['finished_at_ms'] - before['finished_at_ms'] + before['model_ms'],
            after['prefill_ms'], after['reused'])


def verify():
    data, jobs, check, identity = map(read, [
        'results.json', 'tasks.json', 'controls.json', 'identity.json'])
    for key, name in [('tasks', 'tasks.json'), ('protocol', 'protocol.md')]:
        assert identity[key] == hash_bytes((root / name).read_bytes().replace(b'\r\n', b'\n'))
    assert len({identity[k] for k in ('first_engine', 'second_engine', 'installed_engine')}) == 3
    assert all(len(s) == 64 and len(bytes.fromhex(s)) == 32 for k, s in identity.items()
               if k != 'application_base')
    keys = ['web', 'board', 'memo']
    tags = [key + arm for key in keys for arm in ('Off', 'On', 'Installed')]
    assert set(data) == set(tags + ['chainOnce', 'chainRepeat', 'fileCheck', 'memoRepeat', 'chainFixed'])
    for tag, row in data.items():
        assert row['tag'] == tag
        reqs = row['requests']
        assert row['elapsed_ms'] > 0 and reqs[0]['reused'] == 0
        assert all(0 <= q['reused'] <= q['prompt'] <= 65536 and q['output'] > 0
                   for q in reqs)
        assert sum(q['model_ms'] for q in reqs) <= row['elapsed_ms'] + 250
        assert all(q['finished_at_ms'] <= row['elapsed_ms'] + 150 for q in reqs)
        assert all(q['outcome'] == 'complete' or (
            q['role'] == 'review' and q['reason'] == 'length') for q in reqs)
        slot = row['slot']
        if not row['enabled']:
            assert not any(slot.values())
        else:
            assert all(h['n'] in [q['reused'] for q in reqs if q['event'] == 3]
                       for h in slot['hits'])
        if tag not in tags:
            continue
        grade = row['grade']
        task = row['job']
        files = dict(jobs[task].get('files', {}))
        assert grade['initial'] == {k: hash_bytes(v.encode()) for k, v in files.items()}
        if task == 'bulletin':
            files['bulletin.txt'] = files['bulletin.txt'].replace('16:15', '17:35')
        if task == 'status':
            files['quick-reference.txt'] = files['quick-reference.txt'].replace('PENDING', 'Unused')
        assert grade['checks']['intact'] == (grade['final'] == {
            k: hash_bytes(v.encode()) for k, v in files.items()})
        assert row['files_match'] == grade['checks']['intact']
        if tag == 'boardInstalled':
            files['bulletin.txt'] = files['bulletin.txt'].replace('\n', '\r\n')
            assert grade['final'] == {k: hash_bytes(v.encode()) for k, v in files.items()}
        assert set(row['changed']) == {k for k in grade['initial'] if grade['initial'][k] != grade['final'][k]}
        if task == 'clock':
            assert all(x in grade['answer'] for x in ['60', '59', 'rfc3339.html'])
        if task == 'bulletin':
            assert '17:35' in grade['answer']
        if task == 'status':
            assert '418' in grade['answer'] and 'Unused' in grade['answer']

    for key in keys:
        off, on = [data[key + suffix] for suffix in ('Off', 'On')]
        assert off['grade']['initial'] == on['grade']['initial']
        assert off['grade']['final'] == on['grade']['final']
        assert off['requests'][0]['prompt'] == on['requests'][0]['prompt']
        assert all(off['grade']['checks'].values()) and all(on['grade']['checks'].values())
        assert first_return(off)[2] == 0
        assert first_return(on)[2] == on['slot']['hits'][0]['n'] > 0
        if key in ('web', 'memo'):
            src = {t['source_sha256'] for r in [off, on] for t in r['tools'] if t['action'] == 'read_source'}
            assert len(src) == 1
    assert names(data['webOff']['tools']) == names(data['webOn']['tools']) == ['read_source']
    for arm in ('Installed', 'Off', 'On'):
        rows = [data[k + arm] for k in keys]
        wall = sum(r['elapsed_ms'] for r in rows)
        passed = sum(all(r['grade']['checks'].values()) for r in rows)
        windows, reads, reuse = [sum(values) for values in zip(*(first_return(r) for r in rows))]
        print(arm, 'strict', passed, '/ 3, turn ms', wall,
              'first reviews through return ms', windows, 'input ms', reads, 'reused', reuse)
        if arm == 'On':
            assert (wall, windows, reads, reuse) == (447851, 116973, 21449, 42629)
        if arm == 'Off':
            assert (wall, windows, reads, reuse) == (911619, 255123, 164110, 0)
    assert check['shared_chat']
    for c in check['cancel'].values():
        assert c['file_intact'] and c['state'] == 'cancelled' and c['phase'] == 'idle'
        assert c['broker'] == 'interrupted'
    for d in check['declines'].values():
        assert d['unchanged'] and d['bytes'] == 23
        assert d['tools'][-1]['effect'] == 'not_started'
    assert not check['declines']['denyEdit']['response']
    assert [v['reply'] for v in check['recovery']] == ['73', '73, 59', '73, 59']
    assert [v['tools'] for v in check['recovery']] == [['read_file'], ['read_file'], []]
    assert all(v['first_reuse'] == 0 for v in check['recovery'])
    assert [v['model'] for v in check['recovery']] == [
        'inkling2-mini-local', 'qwen4-local', 'inkling2-mini-local']

    one, many = data['chainOnce'], data['chainRepeat']
    assert [x['reused'] for x in one['requests'][2:5:2]] == [14150, 0]
    assert [x['reused'] for x in many['requests'][2:5:2]] == [14150, 16608]
    assert [x['source_sha256'] for x in one['tools']] == [
        x['source_sha256'] for x in many['tools'][:2]]
    assert one['requests'][4]['prefill_ms'] == 73455
    assert many['requests'][4]['prefill_ms'] == 11963
    assert many['elapsed_ms'] - many['requests'][4]['finished_at_ms'] == 153142
    assert many['capture_refusals'] == ['Size']
    assert many['stop_blocks'] == 1 and one['stop_blocks'] == 0
    assert many['requests'][-1]['prompt'] == 24586
    assert len(many['tools']) == 4
    receipt = data['memoRepeat']
    assert [h['n'] for h in receipt['slot']['hits']] == [14145, 16637, 18576]
    assert receipt['grade']['final'] == data['memoOn']['grade']['final']
    assert any(r['reason'] == 'length' and r['role'] == 'review' for r in receipt['requests'])
    assert any(t['decision'] == 'accept' for t in receipt['tools'])
    replay = check['source_replay']
    assert replay['frozen']['original']['decision'] == 'block'
    assert replay['candidate']['original']['decision'] == 'pass'
    for variant in ('invented_title', 'wrong_url', 'remove_supporting_links'):
        assert replay['candidate'][variant]['decision'] == 'block'
    assert replay['candidate']['invented_title']['points_to_second_line_item']
    assert replay['candidate']['invented_title']['tells_to_omit']
    assert all(data['fileCheck']['grade']['checks'].values())
    sample = hash_bytes(b'Doors: 17:35\n')
    assert sample in data['fileCheck']['grade']['answer']
    assert data['fileCheck']['grade']['initial'] == {'final schedule.txt': sample}
    assert data['fileCheck']['grade']['initial'] == data['fileCheck']['grade']['final']
    page = (root / 'index.html').read_text('utf8')
    embedded = page.split('<script id="records" type="application/json">')[1].split('</script>')[0]
    assert json.loads(embedded) == data and '@@' not in page
    assert check['visible']['live'] == {'interruption': False, 'prompt': True, 'settled': True}
    assert check['visible']['first_reconnection_selected_chat'] is False
    assert check['visible']['restart_selected'] == {
        'interruption': False, 'prompt': True, 'settled': True, 'unchanged': True}
    assert check['declines']['denyEditFixed']['response'].startswith('You declined the edit.')
    for tag in ('denyEdit', 'denyEditFixed'):
        assert check['declines'][tag]['tools'][-1] == {
            'name': 'edit', 'state': 'cancelled', 'effect': 'not_started'}
    fixed = data['chainFixed']
    assert fixed['elapsed_ms'] == 148575 and fixed['stop_blocks'] == 0
    assert all(fixed['grade']['checks'].values()) and len(fixed['tools']) == 2
    assert [x['source_sha256'] for x in fixed['tools']] == [x['source_sha256'] for x in one['tools']]
    assert [h['n'] for h in fixed['slot']['hits']] == [14150, 16625]
    print('Verified', len(data), 'timed job records and separate controls.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run the validator without -O so that assertions are checked.')
    verify()
