"""Fresh synthetic work only. These inputs are deliberately small to isolate decode routing."""
import json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'outputs/Qwen4-routing-observer'
APP=ROOT/'outputs/Qwen4-local'
RELEASE=APP/'runtime/rustingstrata.exe'
PROBE=HERE/'observer.exe'
MODEL=next((APP/'models').glob('*00001-of-00002.gguf'))
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    temp=p.with_suffix('.partial')
    temp.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    temp.replace(p)
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def compact(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
SYSTEM='You are a local project assistant. Return a concise answer in the requested form. Use only the supplied facts. If asked to check something, distinguish the evidence from the conclusion.'
PROMPTS={
 'table':'List the squares of the integers 1 through 12 as a single comma-separated line, with no label.',
 'edit':'Rewrite as one friendly sentence that preserves both the color and the deadline. Bring two copper fabric swatches to the workshop by 4 p.m. on Tuesday. Give me only the sentence.',
 'code':'Write just the Python function def padding(length, block): that returns the fewest extra bytes required to reach a multiple of block. Inputs are nonnegative length and strictly positive block. A multiple needs zero padding. No code fences.',
 'latest':'Revision J7 says open the east door at 11:35. Later J8 revises that to the south door at 11:48. A guide has copied J7. Which record governs? Give the ID, door, new time and how many minutes remain to noon in one sentence.',
 'wrong':'A lighting rig has 764 minutes for the entire recording including a one-time 54 minute setup. The venue grants a second limit of 697 minutes including the same setup. Each scene takes 21 minutes. A colleague says the maximum is 33 scenes. Check this, give the maximum and justify the boundary in two brief sentences.',
 'right':'A lighting rig has 764 minutes for the entire recording including a one-time 54 minute setup. The venue grants a second limit of 697 minutes including the same setup. Each scene takes 21 minutes. A colleague says the maximum is 30 scenes. Check this, give the maximum and justify the boundary in two brief sentences.',
 'spanish':'La nota de mayo usa “brisa”. La corrección firmada en junio cambia el nombre a “lluvia”. Escribe en español una sola frase que identifique el nombre vigente y el mes de la corrección.',
 'unknown':'The log shows a reading of 8.2 at 12:00 and 8.6 at 12:30. At 12:10 the entry is marked sensor offline. What was the actual reading at 12:10? One brief sentence, without estimating.',
 'tool':'Given a lookup tool taking a filename and a row number, write the exact JSON arguments for reading row 17 of cedar.csv. The required keys are filename and row. Return JSON only.',
 'join':'The schedule gives Arc 7 kits and Beryl 13 kits. Arc returned 2. The 13 listed for Beryl already excludes its 3 returns. Give the combined net kit count and explain it in a sentence.'}
ORDER=list(PROMPTS)
CAP=112
def payload(key):
    return dict(model='qwen4-local',messages=[dict(role='system',content=SYSTEM),dict(role='user',content=PROMPTS[key])],
        temperature=0,seed=921731,max_tokens=CAP,reasoning_effort='none',chat_template_kwargs={'enable_thinking':False},stream=False)
def lock():
    if not PROBE.exists():raise FileNotFoundError(PROBE)
    baseline=read(ROOT/'outputs/Qwen4-backend-study/native-loader-controls.json')['original_executable_sha256']
    assert sha(RELEASE)==baseline
    build=read(OUT/'build.json')
    assert sha(PROBE)==build['binary_sha256'] and build['patch_sha256']==sha(OUT/'observer.patch')
    known=read(ROOT/'outputs/Qwen4-weight-transfer/lineage.json')
    for name,ref in known['shards'].items():assert (MODEL.parent/name).stat().st_size==ref['bytes']
    plan=dict(date='2026-12-12',goal='Verify whether observing a copy of every target router score preserves the native eight-expert calculation and the visible answer. Collect ranks 9-16 without selecting those experts.',
        device='RTX 4060 desktop. Unmodified SC117 UD-IQ4_XS GGUF. Single-GPU hybrid CPU execution, native Q8 context 135168, 2048-token chunks, 8 CPU workers, fixed expert placement, greedy decoding. Short synthetic work only.',
        scope='Backend diagnostic. No writing into the daily application or model files. The ordinary service is checked idle, temporarily unloaded and warmed after research. Isolated loopback endpoint per process, private temporary key, no external search or chat content. No weight changes, wide execution, driver changes or rental.',
        fixed_design='First match stock, research no extra device copies and research with shadow device buffer at MTP 0. Native slot count matched using a common free-memory target, with per-layer placement checked between traced arms. Two runs per case per condition. First stock, then no-copy and copy. For the research no-copy process also run each case with all probes off. Cold slots erased only inside research server. Within-process forwards then reverse order. Compare exact answer bytes, token count and finish reason, prefill bytes, token sequence fingerprints, per-step vocabulary-logit fingerprints and original mailbox bytes. Release supplies visible response and token counts only. No inference-speed claims from diagnostic kernels.',
        extra='After no-draft controls pass, test MTP 1 on the same short workload as a distinct paired replication. Keep drafting and no-drafting results separate. Only committed target rows participate in statistics. A cutoff or EOS prediction that was never emitted is excluded. Use the first shadow replicate for aggregate ranks. The repetitions are controls, not independent examples.',
        gates='Every paired result must agree under the common configuration. Identify the first divergence and stop widening if any fails. Reconstruct selected indices and normalized weights from all 256 router scores using a stable descending sort and a softmax or sigmoid matching the recorded config. Flag any tie at the 8/9 boundary. Top-eight set must match the native mailbox, absolute normalized coefficient error below 0.00001. Include all 40 layers where committed target rows are present. No sample of task outcomes can prove overall equivalence.',
        analysis='Report upper tail probability mass, ratio of mass at proposed widths to mass at eight, 8/9 discontinuity and overlap of proposed extra picks with existing static GPU placement. Report layer and prompt variation. Compare earlier candidate masks from synthetic ledgers with random expectation without refitting. No next-expert activations are evaluated. Magnitudes and usefulness remain unknown.',
        decisions='Only if the observation controls pass should a new intervention build be considered. This study does not justify changing k, claiming a performance improvement or installing a new default. If the toolchain or memory environment differs, record corrections in a separate receipt.',
        fixture_system=SYSTEM,prompts=PROMPTS,requests_sha256={k:digest(compact(payload(k)).encode()) for k in ORDER},
        inventory={name:ref['bytes'] for name,ref in known['shards'].items()},release_sha256=baseline,research_sha256=build['binary_sha256'],
        source_sha256={n:sha(HERE/n)for n in ('observer.rs','build.py','fixtures.py','run.py','inspect_probe.py')})
    p=OUT/'protocol.json'
    if p.is_file():assert read(p)==plan
    else:save(p,plan)
    return plan
if __name__=='__main__':print(lock()['goal'])
