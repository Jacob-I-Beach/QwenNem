"""Read installed source and completed synthetic artifacts only. No client process or model."""
from pathlib import Path
import json,re,hashlib,collections
H=Path(__file__).resolve().parent;P=H.parent;ROOT=P.parent;O=ROOT/'outputs';OUT=O/'Qwen4-web-research'
T=O/'Qwen4-local/tools';R=P/'qwen4-media/desktop-runtimes/sampler-1e90253a1502bcb64'
def scan():
    def src(p):return p.read_text('utf8')
    app=src(R/'lib/chunks/acpAgent-37DHXZTG.js')
    tools=src(R/'lib/chunks/chunk-Z44Y3ZQN.js')
    search=src(R/'lib/chunks/chunk-2EV52OEE.js')
    fetch=src(R/'lib/chunks/chunk-X6N7BIG3.js')
    files=[R/'lib/chunks'/k for k in ('acpAgent-37DHXZTG.js','chunk-Z44Y3ZQN.js','chunk-2EV52OEE.js','chunk-X6N7BIG3.js')]
    base=src(T/'public_sources.py')
    assert 'QWEN_CODE_MAX_TOOL_CONCURRENCY"],10' in app
    assert 'readOnlyHint===true?"read":"other"'in tools
    assert 'isAutoEligibleDashScopeHost'in search and 'qwen-subscription'in search
    assert 'MAX_CONTENT_CHARS=1e5'in fetch and 'verifiedExtract'in fetch
    assert 'verified.length === 5' in src(T/'web-evidence.mjs')
    assert 'len(passages)<5'in base and '[:600]'in base and '[:6]'in base
    assert 'for raw in sys.stdin.buffer:'in src(T/'local_notes.py')
    engine=P/'qop28/engine/src/chat.rs'
    assert 'loop {'in src(engine).split('pub fn parse_calls(')[1].split('Some((text[..start]')[0]
    archived={}
    for folder in [P/'qop29/sessions',P/'qop30/sessions']:
        freq=collections.Counter()
        for p in folder.glob('*.json'):
            z=json.loads(p.read_bytes())
            if not z.get('live'):continue
            for turn in z['events']:
                for v in turn['views']:
                    if v.get('actions'):freq[len(v['actions'])]+=1
        archived[folder.parent.name]=dict(sorted(freq.items()))
    payload=dict(app=json.loads((R/'manifest.json').read_bytes())['desktopVersion'],
        files={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in files+[engine]},
        eligible_default=10,old_snippets=5,old_chars_per_snippet=600,old_search_max=6,
        old_fetch_excerpts=5,archived_synthetic_groups=archived,
        note='Static inspection of installed Desktop code and the archived Rust parser. Distributions use earlier synthetic sessions only and count actions of any kind in one model response. No live transcript content.')
    (OUT/'static.json').write_text(json.dumps(payload,indent=2)+'\n',encoding='utf8',newline='\n')
    print(archived)
if __name__=='__main__':scan()
