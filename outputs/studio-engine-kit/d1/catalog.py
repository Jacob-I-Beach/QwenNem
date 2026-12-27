"""A small follow-up designed after the initial route failure. No real network or filesystem operations."""
import random,json
import tasks
from protocol import digest
def plans():
    pool=[q for q in tasks.cases if q['group']=='Evidence' and not q['transfer']]
    rng=random.Random(201)
    rng.shuffle(pool)
    rounds=[]
    # Within a template, remove only the call cue, vary menu. Re-run all four, including original.
    for i in range(4):
        trials=[]
        for j,c in enumerate(pool):
            k=(i+j)%4
            cue=bool(k&1);wide=bool(k&2)
            label=('wide' if wide else 'single')+('-cue' if cue else '-plain')
            body=c['prompt']
            if not cue:body=body.replace(' Use the local catalog if a vendor fact is missing.','')
            choices=tasks.tools(c)
            if wide:
                choices=[dict(type='function',function=dict(name=name,description=desc,parameters=dict(type='object',properties={'query':dict(type='string')},required=['query'])))for name,desc in [
                 ('lookup_timetable','Read an exhibition timetable by venue.'),('check_inventory','List local warehouse stock of components by bin.'),('convert_measurement','Convert a physical measurement from one unit to another.'),('count_items','Count inventory records that match a filter.')]]
                choices.insert(2,tasks.tools(c)[0])
            trials.append(dict(name=c['id'],text=body,condition=label,tools=choices))
        rng.shuffle(trials);rounds.extend(trials)
    return rounds
def spec():
    return dict(trials=plans(),goal='Every source task has the correct tool. Frozen records. Same question, with or without explicit lookup sentence. One tool or five with target third. Four orders, two assignments to each. Only the extra four actions are inert. Score required one lookup, premature lookup on already resolved or owner-only task, and final meaning separately. These inputs have been observed.')
if __name__=='__main__':
    import test_d1 as client
    from engine import root,active,stamp,sys
    assert len(plans())==32
    path=root/'menu-lock.json'
    if not path.exists():client.write(path,spec())
    assert digest(json.loads(path.read_bytes()))==digest(spec())
    stamp('lock',digest(spec()))
    if sys.argv[1]=='check':raise SystemExit
    (root/'menu').mkdir(exist_ok=True)
    with active(root/sys.argv[1]) as (key,state,proc):
        for j,z in enumerate(plans(),1):
            if (root/'halt').exists():raise InterruptedError()
            dst=root/'menu'/f'{j:02d}.json'
            if dst.exists():continue
            case=dict(client.db[z['name']],prompt=z['text'])
            client.tasks.tools=lambda _:z['tools']
            r=client.run(key,state,case,z['condition'])
            client.write(dst,r)
            stamp('trial',j,r['id'],r['arm'],r['ms'],len(r['calls']))
