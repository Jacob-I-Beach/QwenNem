from pathlib import Path
import json,hashlib,datetime
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'outputs/Qwen4-auto-format'
def enc(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def digest(v):return hashlib.sha256(v).hexdigest()
def sha(path):return digest(path.read_bytes())
def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.partial')
    temp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    temp.replace(path)
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def first_lock():
    import check_selector
    tests=check_selector.check()
    plan=dict(stage='Freeze selector, menu and comparison before authoring new tasks. No reserved test family accessed.',hashes={name:sha(HERE/name) for name in ['selector.py','classify.py','check_selector.py']},
      tests=tests,arms='A ordinary, S automatic Python selector, M investigator-specified field type and required evidence. Each gets real native sessions with the same time and thinking limits. A separate local student menu probe sees the user request only. Do not substitute probe calls for measured agent outcomes.',
      design='Compare strict finished work on 18 mixed new tasks across three balanced permutations of all six arm orders. Include implicit and explicit typed handoffs, quoted instructions, revised requests, missing inputs, real scoped file work and open prose. One isolated agent per trial. Lock cases and assessment separately. Count a helpful question separately from mere abstention.',
      hypothesis='Grammar should reduce extra text on explicit machine-readable handoffs. A wrong trigger can suppress necessary questions or tool calls. Separate selection and delivery, wrong facts, side effects, time, and grading sensitivity.')
    p=OUT/'selector-lock.json'
    if p.exists():
        x=read(p);x.pop('created')
        assert plan==x
    else:save(p,dict(plan,created=utc()))
    return sha(p)
if __name__=='__main__':print(first_lock())
