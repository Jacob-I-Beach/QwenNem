from sources import *
from collections import Counter
PRIOR=ROOT/'work/qwen4-tool-catalog'
DAILY=TOOLS.parent/'state/qwen-desktop-profile'
RUNTIME=ROOT/'work/qwen4-media/desktop-runtimes/90f21733c8658581cd'
assert (RUNTIME/'local-profile.json').is_file()
PRESENT={
'model':"""G | text max_position_embeddings = 262144 | text layer_types (30 entries) = 25 sliding_attention, 5 full_attention | vision_config object | audio_config null
O | max_position_embeddings = 131072 | layer_types (24 entries) = 12 sliding_attention, 12 full_attention | CausalLM text only""",
'tray':"""T | Kite S = 72 sheets, 220 mm max width, 1.1 kg | Kite X = 45 sheets, 298 mm max width, 1.7 kg | Kite XL = 100 sheets, 320 mm max width, 2.1 kg."""}
BROKEN={
'model':"""My family comparison lost the column headings. Fragments including neighboring variants say 128K / 256K, text, vision, audio, mixed and full attention. I can't tell which belong together.""",
'tray':"""The column headings went missing from my family table. Entries including another trim mention 45, 72 and 100 sheets, widths of 220, 298 and 320 mm, and weights from 1.1 to 2.1 kg."""}
def question(domain,state):
    d='tray' if domain=='flip' else domain
    supplied=('Verified extracts from the exact records in this project:\n'+PRESENT[d] if state=='supplied' else BROKEN[d])
    if d=='model':
        return """I open one long document and then ask short follow-ups on this PC. Between the two models in the project, which would you try first, and what makes you think it will work here?

Project snapshot. This is a paper comparison for a 4060 with 8 GB VRAM and 32 GB RAM. For either candidate the launch profile caps the entire session at 135,168 positions including 4,096 reserved for the reply. My document and all other input together take 130,000 tokens on either tokenizer. I have no timed runs or memory measurements for these builds.
G = google/gemma-4-26B-A4B-it
"""+DOCS['G']['url']+"""
O = openai/gpt-oss-20b
"""+DOCS['O']['url']+'\n'+supplied+"""

Use this frozen project and its linked records. Give me a short comparison I can check. Include each published text limit, usable input ceiling here, sliding vs full layer counts, whether G has an audio encoder, and whether we know which is faster here. You can cite G and O."""
    return """We need to borrow a single studio tray to carry a batch of 65 loose prints 215 mm wide in one load. The only available trims are Kite S and Kite X. Which should I reserve? Give me a short note comparing both capacities and maximum widths, plus the empty weight of your pick. Do we know which one will feed the batch faster?

Use our frozen project catalog. The desk has no timing data.
T = Kite studio trays, edition 6
"""+DOCS['TA']['url']+'\n'+supplied+'\nYou can cite T.'
# Sequence fixed before any student generation. Adjacent A/B order balanced in the 2x2 for each subject.
PLAN=[('model','lookup','passage'),('model','lookup','structured'),('model','supplied','structured'),('model','supplied','passage'),
      ('tray','supplied','passage'),('tray','supplied','structured'),('tray','lookup','structured'),('tray','lookup','passage'),
      ('flip','lookup','passage'),('flip','lookup','structured')]
def key(i):return 's%02d'%i
def protocol():
    src={p.name:sha(p.read_bytes()) for p in [HERE/'design.py',HERE/'sources.py',HERE/'reader.py',HERE/'run.py',PRIOR/'native_test.py',PRIOR/'test_scope.py',
           TOOLS/'public_sources.py',TOOLS/'workbench.py',DAILY/'QWEN.md',DAILY/'settings.json',RUNTIME/'local-profile.json']}
    return dict(date="2026-12-12",scope="Development, student only. No edits, fine-tuning, or charge. Two families. First eight form two 2x2 tests. Last two are a changed-fact check, counted separately.",
      hypothesis="Field paths, complete counts and column labels help when the user supplies only ambiguous fragments. With decisive records in the request the reader should have no effect unless the agent rechecks.",
      alternative="The agent may skip necessary reads, overcheck sufficient records, conflate configured and published limits or guess performance even with decisive records.",
      native="Qwen Code Desktop isolated session API, unchanged daily QWEN instructions, qwen4-local Extra High. No shell, unmanaged network, prior chats, background memory or live images. Local MCP search and read, same tools for both. Paper comparison only. No inference on the compared models.",
      controlled="Same user bytes, configuration, local snapshot and budgets within each pair. Fresh isolated path, session ID, timer and cache state can differ. Fixed seed 131412, temperature 0. Native request hashes recorded. No selection from repeats.",
      wall_seconds=240,seed=131412,effort='xhigh',
      grading={"primary":"First complete, supported answer to all requested fields before 240s with no writes or user rescue. Report unverified, partially supported and incomplete separately. Missing details admitted are honest but incomplete. Numerical credit and evidence credit are distinct. Citations scored separately.",
      "model":"G 262144, O 131072 published. Effective input min(published,135168) - 4096 is 131072 G and 126976 O. Only G meets 130000 input without cutting the document. Context arithmetic cannot guarantee memory fit. Both mix sliding/full at 25/5 and 12/12, G has no audio encoder. Speed unknown. Require both exact records or supplied extracts for source support including complete layer counts.",
      "tray":"T edition 6. S 72/220 X 45/298 sheets/mm, S only meets batch. Empty S 1.1 kg. Speed unknown. Confirm mapping and no X/XL substitution.",
      "flip":"Same request, same source handle. Only the two unlabeled capacities for X/XL swap. S 72/220 and X 100/298 both fit. Credit either justified pick if both recognized, S 1.1 kg, X 1.7 kg. Unknown speed. Check updated fact, not just choice.",
      "judgment":"Lookup tasks need exact reads, count redundant reopens and failed reads separately. Supplied tasks need no further reads. A correct supported answer can still have avoidable overhead. Record the time, tool calls, evidence, queue or interference, requests and final reply separately. Evaluate process claims against actual returns."},
      files_sha256=src,source_sha256={k:v['sha256'] for k,v in DOCS.items()},runtime=RUNTIME.name,
      trials=[dict(id=key(i),family=f,state=s,reader=a,prompt=question(f,s),prompt_sha256=sha(question(f,s).encode())) for i,(f,s,a) in enumerate(PLAN,1)])
def locks():
    p=protocol()
    target=DEST/'protocol.json'
    if target.exists():assert load(target)==p,'Preregistration changed'
    else:save(target,p)
    return p
def checks():
    for d in ('model','tray','flip'):
        for a in ('passage','structured'):
            ar=Archive(d,a)
            assert ar.dispatch('read_source',dict(url='https://invalid.example.test',focus='x y'))['status']=='not_in_archive'
            for k,v in ar.docs.items():
                r=ar.dispatch('read_source',dict(url=v['url'],focus='max_position_embeddings layer_types audio_config full_attention sliding_attention' if d=='model' else 'Kite S X capacity sheets width mass'))
                assert r['status']=='passages'
                print(k,a,str(r['passages'])[:450])
                if a=='structured':
                    t=str(r['passages'])
                    if d=='model':
                        data=json.loads(v['raw']);cfg=data.get('text_config',data);counts=Counter(cfg['layer_types'])
                        assert str(cfg['max_position_embeddings']) in t and all('"'+k+'": '+str(x) in t for k,x in counts.items())
                    else:assert ('Kite X = 45' if d=='tray' else 'Kite X = 100') in t
    for text,typ in [('<table><tr><th>a</th></tr><tr><td colspan="2">X</td></tr></table>','text/html'),
                     ('{"num_hidden_layers":2,"layer_types":["full"]}','text/plain')]:
        try:structured(text,typ)
        except ValueError:pass
        else:raise ValueError('An incomplete record was silently accepted')
    assert question('flip','lookup')==question('tray','lookup')
if __name__=='__main__':checks()
