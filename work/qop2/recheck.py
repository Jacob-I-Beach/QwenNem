"""Read-only CPU verification for the packaged measurements. Uses only standard Python."""
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import json

root = Path(__file__).resolve().parent
if root.name == "qop2":
    root = root.parents[1]
data = root / 'outputs' / 'Qwen4-routing-observer'
width = data / 'width-pilot'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(path):
    return sha256(path.read_bytes()).hexdigest()

def compact(val):
    return json.dumps(val, sort_keys=True, separators=(',', ':'), ensure_ascii=False)

def decode(text, flex):
    def members(pairs):
        if len(pairs) != len(dict(pairs)):
            raise ValueError("duplicate key")
        return dict(pairs)
    text = text.strip()
    fence = chr(96) * 3
    if flex and text.startswith(fence) and text.endswith(fence) and text.count(fence) == 2:
        text = text[3:-3].strip()
        if text.lower().startswith('json'):
            text = text[4:].lstrip()
    try:
        x = json.loads(text, object_pairs_hook=members)
    except ValueError:
        return None
    if flex:
        for _ in range(4):
            if not isinstance(x, (dict, list)):
                break
            values = list(x.values()) if isinstance(x, dict) else x
            if len(values) == 1 and isinstance(values[0], (list, dict)):
                x = values[0]
            else:
                x = values
                break
    return x

def check():
    if not __debug__:
        raise SystemExit("Run without -O. The verification uses assertions.")
    if (root/'SHA256.json').is_file():
        for name, expected in read(root/'SHA256.json').items():
            assert sha(root / name) == expected, name
    for folder, patch in [(data, 'observer.patch'), (width, 'width.patch')]:
        assert sha(folder/patch) == read(folder/'build.json')['patch_sha256']
    plan = read(data/'protocol.json')
    for name, digest in plan['source_sha256'].items():
        assert sha(root/'work/qop2'/name) == digest, name
    measured = read(data / 'verification.json')
    checked = emitted = total = 0
    for m in [0, 1]:
        rows = read(data / f'requests-mtp{m}.json')
        assert len(rows) == 80 and {r['key'] for r in rows} == set(plan['prompts'])
        total += len(rows)
        for key in plan['prompts']:
            cases = [r for r in rows if r['key'] == key]
            assert len(cases) == 8
            assert {(r['mode'],r['rep']) for r in cases} == {(t,i) for t in ['release','off','mailbox','shadow'] for i in (1,2)}
            for r in cases:
                assert r['input_hash'] == plan['requests_sha256'][key]
                assert r['answer_sha256'] == sha256(r['answer'].encode()).hexdigest()
                assert r['mtp'] == m
            traced = [r for r in cases if r['mode'] in ('mailbox','shadow')]
            shadow = [r for r in traced if r['mode'] == 'shadow']
            for subset, keys in [(cases, ['slots','answer','finish','prompt_n','generated']),
                                 (traced, ['prefill_bytes_sha256','sequence_fingerprint','logit_sequence_sha256','native_top8_sha256','placement_sha256']),
                                 (shadow, ['score_dump_sha256'])]:
                for field in keys:
                    assert len({r[field] for r in subset}) == 1, (key, field)
            for r in shadow:
                assert r['set_mismatch'] == r['order_mismatch'] == 0
                assert r['weight_max_error'] < 1e-5
                checked += r['row_checks']
                emitted += r['verified_committed_rows']
    assert total == measured['matched_requests'] == 160
    assert checked == measured['total_layers_selected_rows']
    assert emitted == measured['committed_layer_scores_with_repeats']
    print('Verified observer receipts.', total, 'requests,', checked, 'checked rows,', emitted, 'committed rows.')
    p = read(width/'protocol.json')
    for name, digest in p['frozen_hashes'].items():
        if not name.endswith('.exe'):
            assert sha(root/'work/qop3'/name) == digest, name
    assert p['observer_control'] == sha(data/'verification.json')
    assert sha(root/'work/qop3/structure.py') == read(width/'structure-diagnostic.json')['sha256']
    all_rows = read(width/'answers.json')
    anchors = read(width/'anchors.json')
    results = read(width/'results.json')
    extra = read(width/'wrapper-audit.json')['summary']
    assert len(all_rows) == results['requests'] == 120
    assert len(anchors) == 6 and len({x['trace']['seq'] for x in anchors}) == 1
    assert all(x['trace']['count'] == 46 for x in anchors)
    assert len({r['trace']['residence_sha'] for r in all_rows + anchors}) == 1
    assert all(r['trace']['set_errors'] == 0 and r['trace']['maximum_error'] < 1e-5 for r in all_rows + anchors)
    assert sum(r['trace']['validated_rows'] for r in all_rows + anchors) == results['row_checks']
    paired = defaultdict(dict)
    passes = {}
    for mode in p['models']:
        selected = [r for r in all_rows if r['arm']==mode]
        assert [r['key'] for r in selected] == p['order'] and len(selected)==20
        strict, flex = set(),set()
        for r in selected:
            k = r['key']
            paired[k][mode] = r
            for output,s in [(False,strict),(True,flex)]:
                if r['finish']=='stop' and compact(decode(r['answer'],output)) == compact(p['reference'][k]):
                    s.add(k)
            assert (k in strict) == r['grade']['exact']
            assert r['trace']['count'] == r['timings']['predicted_n']
        passes[mode] = flex
        entry = results['settings'][mode]
        assert len(strict) == entry['strict'] and len(flex) == extra[mode]['relaxed']
        assert sorted(flex - passes['base']) == extra[mode]['rescued']
        assert sorted(passes['base'] - flex) == extra[mode]['lost']
        assert len({k[:-1] for k in flex if k[:-1]+'a' in flex and k[:-1]+'b' in flex}) == extra[mode]['correct_pairs']
        seconds = sum(r['wall_s'] for r in selected)
        tps = sum(r['trace']['count'] for r in selected)/(sum(r['timings']['predicted_ms'] for r in selected)/1000)
        assert round(seconds,3)==entry['wall_s'] and round(tps,3)==entry['decode_tps']
        print(mode, len(strict), 'exact,', len(flex), 'after cleanup,', round(seconds,3), 's')
    for k, rows in paired.items():
        assert rows['base']['answer'] == rows['repeat']['answer']
        for key in ('pre','scores','routes','seq','logits'):
            assert rows['base']['trace'][key] == rows['repeat']['trace'][key], (k,key)
    assert set.union(*passes.values()) == (passes['base'] | passes['k12'])
    print('Verified all 120 grades and all 20 repeated eight-expert answers. No model calls.')
if __name__ == '__main__':
    check()
