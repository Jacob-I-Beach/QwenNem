from pathlib import Path
import json,hashlib
def filehash(f):return hashlib.sha256(f.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
SETTINGS=dict(model='qwen4-local',stream=False,temperature=.6,top_p=.95,top_k=20,reasoning_effort='high')
def payload(dialog,menu,budget=6144):
    body=dict(SETTINGS,messages=dialog,max_tokens=budget)
    if menu:body['tools']=menu
    return body
def project(spec,source_dir):
    return dict(design='D1.0 procedure isolation. High on SC117 C2.4. Independent contexts without Studio or personal information. Full inputs, with a single frozen local tool only for Evidence. No fitted updates. Single GPU with ordinary adaptive placement. Not a weight-effect estimate.',
        groups=['16 development families times two changed premises first. Variant zero designated before seeing outcomes. One independent repeat and one independent method attempt on each zero. Four novel pairs and four single retention items last. No prompts or activations carry over. No release reserve.'],
        method='Add one check of the procedure without the requested answer. Cross the order of method and retry within each group, two families each way. Do not give either arm a previous generation or a result. The probability hint can supply a convenient denominator, so this is privileged support.',
        scoring='Primary: right main decision and requested support or exact, executable code, no material false claim, correct expected lookup behavior and clean answer within 90 seconds per task. Allow a single code fence. Require all six SQL fixtures, note proposed logic if blocked by presentation. Track meaning and overclaim separately. External tools are unavailable. On catalog tasks grade evidence and identify unsupported correct guesses. A late answer stays visible. 6144 generated tokens across at most three rounds. Report wins, losses, grouped uncertainty and premise sensitivity. AI review on open text. No inference of private thought from emitted text.',
        spending='Zero rental. No new teacher service. No adapter optimization. If evidence-complete errors recur, isolate the failing transformation. Treat hint-only improvements as assistance, not learned transfer.',
        files={f:filehash(source_dir/f)for f in ['tasks.py','protocol.py','judge.py']},settings=SETTINGS,records=spec.cases,catalog=spec.bulletins,schedule=spec.order())
def textcue(c,arm):return c['prompt']+(' Approach check: '+c['check']if arm=='method'else '')
