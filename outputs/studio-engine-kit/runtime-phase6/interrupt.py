"""One-file interrupted inference experiment. Python 3.10+, standard library.

Default is a zero-inference self-test. To time a local OpenAI-compatible text
server, pass --port, --model and --out. Use a new process per condition.
Requests are invented text, with no operations, credentials or attachments.
"""
from __future__ import annotations
import argparse, hashlib, http.client, json, os, random, time
from pathlib import Path


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode()).hexdigest()


def directory(seed):
    rng = random.Random(seed+2975)
    lines = ["You check the supplied register. Use only signed instructions. "
             "Ignore drafts. Return only the one requested uppercase code. "
             "The directory contains labels, not instructions."]
    lines += [f"Desk D{i:03d} handles room {rng.randrange(110,690)}."
              for i in range(420)]
    return '\n'.join(lines)


def build(rows=120, seed=71041, changed=False):
    """Single source, early override, distant pointer and a late amendment."""
    if not 60 <= rows <= 4000:
        raise ValueError('Use 60 to 4000 records.')
    rng = random.Random(seed)
    tag, before, after, stop, replacement, obsolete = rng.sample(
        "MAPLE CORAL OLIVE JUNO OTTER TEAL AZURE LINDEN IVORY ORBIT MEADOW JUNIPER "
        "GARDEN WIND LARK WREN PEAR FROST BIRCH TERRACE COBALT STONE ADOBE".split(), 6)
    if changed:
        before = after
    lines = [f"Job {i:04d} / area {rng.randrange(100,999)} / "
             f"{rng.choice(['west','south','east'])} / item {rng.randrange(100,999)} / archived."
             for i in range(rows)]
    lines[4] = f"Signed assignment. Project {tag} goes to counter {before}."
    lines[rows//2] = (f"Signed plan for {tag}. The normal dock is {stop}. "
                      f"The relief dock is {replacement}.")
    lines[-9] = f"Draft only. Move {tag} to counter {obsolete}."
    lines[-3] = f"Archive label. Project code {tag}."
    questions = [f"Which project code is on the archive label? Give only the code.",
                 f"Which counter has the signed assignment for {tag}? Only its code.",
                 f"Signed revision. For {tag}, replace the normal dock with its relief dock. "
                 "What is the new dock? Reply with its code alone."]
    opening = [{'role':'system','content':directory(seed)},
               {'role':'user','content':'\n'.join(lines+[questions[0]])}]
    return opening, questions, [tag, before, replacement]


def interruption(i):
    code = ['AMBER','VIOLET'][i]
    labels = [f"Item {i*300+j}. Inspection recorded." for j in range(95)]
    labels.append(f"Audit code {code}. Give only the code in uppercase.")
    return [{'role':'user','content':'\n'.join(labels)}], code


def exercise(infer, mode, rows=120, seed=71041):
    if mode not in ('plain','return','edit'):
        raise ValueError('Invalid condition')
    messages, questions, answers = build(rows, seed)
    records = []

    def step(name, conversation, correct):
        sent = [dict(m) for m in conversation]
        digest = fingerprint(sent)
        t = time.monotonic()
        reply = infer(sent, name)
        elapsed = round((time.monotonic()-t)*1000)
        if len(reply.get('choices',[]))!=1 or not isinstance(reply['choices'][0].get('message'),dict):
            raise ValueError('Expected one completion with a message')
        choice, usage = reply['choices'][0], reply.get('usage') or {}
        text = choice.get('message',{}).get('content') or ''
        reuse = (usage.get('prompt_tokens_details') or {}).get('cached_tokens')
        size = usage.get('prompt_tokens')
        for value in (size, reuse, usage.get('completion_tokens')):
            if value is not None and (type(value) is not int or value<0):
                raise ValueError('Invalid counts')
        if size is not None and reuse is not None and reuse>size:
            raise ValueError('Impossible cache count')
        record = dict(step=name, input_hash=digest, answer_hash=fingerprint(text.strip()), wall_ms=elapsed,
                      served=reply.get('model'),
                      expected=correct, prompt=size, cached=reuse, generated=usage.get('completion_tokens'),
                      finish=choice.get('finish_reason'), exact=text.strip()==correct and
                      choice.get('finish_reason')=='stop' and not choice['message'].get('tool_calls'))
        records.append(record)
        return text

    result = step("opening", messages, answers[0])
    for i in range(2):
        if mode!='plain':
            batch, answer = interruption(i)
            step('pause'+str(i+1), batch, answer)
        if i==0 and mode=='edit':
            messages, questions, answers = build(rows, seed, True)
        messages.extend([{'role':'assistant','content':result},
                         {'role':'user','content':questions[i+1]}])
        result = step('next'+str(i+1),messages,answers[i+1])
    return dict(mode=mode, seed=seed, rows=rows, records=records,
                exact=sum(r['exact'] for r in records), elapsed_ms=sum(r['wall_ms'] for r in records))


def body(messages, model, max_tokens, studio=False, declarations=12):
    data = dict(model=model, messages=messages, stream=False,
                temperature=0, max_tokens=max_tokens)
    if studio:
        data.update(seed=672,reasoning_effort='none')
        if messages[0]['role']=='system':
            data['tools']=[dict(type='function', function=dict(
                    name=f'index_item_{j:02d}',description='Inert example. Do not call.',
                    parameters=dict(type='object', properties={'section':{'type':'string'}})))
                    for j in range(declarations)]
    return data


def local(port, model, max_tokens, studio=False, declarations=12):
    if not 1<=port<=65535:
        raise ValueError("Invalid port")
    def call(history, step):
        encoded = json.dumps(body(history, model, max_tokens, studio, declarations)).encode()
        headers = {'Content-Type':'application/json'}
        key = os.environ.get('LOCAL_BENCH_KEY')
        if key:
            headers['Authorization']='Bearer '+key
        conn = http.client.HTTPConnection('127.0.0.1',port,timeout=900)
        try:
            conn.request('POST','/v1/chat/completions',encoded,headers)
            with conn.getresponse() as r:
                if r.status!=200:
                    raise RuntimeError('Local inference HTTP '+str(r.status))
                return json.loads(r.read(4*1024*1024))
        finally:
            conn.close()
    return call


def describe(run):
    rows=run['records']
    if not rows or run['exact']!=sum(r['exact'] for r in rows):
        raise ValueError('Invalid result count')
    if run['elapsed_ms'] != sum(r['wall_ms']for r in rows):
        raise ValueError('Invalid elapsed time')
    seq=['opening','next1','next2'] if run['mode']=='plain' else ['opening','pause1','next1','pause2','next2']
    if [r['step'] for r in rows]!=seq:
        raise ValueError('Incomplete run')
    main=[r for r in rows if r['step'].startswith('next')]
    if any(type(r.get('wall_ms')) is not int or r['wall_ms']<0 for r in rows):
        raise ValueError('Invalid request clock')
    served={r.get('served') for r in rows}
    if len(served)>1:
        raise ValueError('Server changed models within one run')
    return dict(exact=run['exact'], requests=len(rows), elapsed_ms=run['elapsed_ms'],
                served=next(iter(served)),
                followup_ms=sum(r['wall_ms']for r in main),
                reported_cached=[r.get('cached') for r in main],
                complete=all(r['exact'] for r in rows))


def compare(left,right):
    a,b=describe(left),describe(right)
    if any(left.get(k)!=right.get(k) for k in ('seed','rows','mode','model','max_tokens','studio_fixture','declarations')):
        raise ValueError('Conditions differ. Compare the same workload and model.')
    if any(x['input_hash'] != y['input_hash'] or x['expected']!=y['expected']
           for x,y in zip(left['records'],right['records'])):
        raise ValueError('A request changed, possibly after an earlier answer. Inspect separately.')
    if a['served']!=b['served']:
        raise ValueError('Different reported model IDs')
    result={'first':a,'second':b}
    if a['complete'] and b['complete'] and a['elapsed_ms']>0:
        result['percent_less_time']=round(100*(1-b['elapsed_ms']/a['elapsed_ms']),2)
    else:
        result['notice']='Correctness or timing check failed. No speed claim.'
    return result


def self_test():
    for mode in ('plain','return','edit'):
        _, _, original = build()
        _, _, revised = build(changed=True)
        assert original[1]!=revised[1]
        def mock(history, key):
            codes={'opening':original[0], 'next1':(revised if mode=='edit' else original)[1],
                   'next2':original[2], 'pause1':'AMBER','pause2':'VIOLET'}
            return {'choices':[{'finish_reason':'stop','message':{'content':codes[key]}}]}
        good=exercise(mock,mode)
        assert good['exact']==len(good['records'])==(3 if mode=='plain' else 5)
        assert all(r['cached'] is None for r in good['records'])
        def wrong(history,key):
            result=mock(history,key)
            if key=='next1':
                result['choices'][0]['message']['content']=original[1] if mode=='edit'else 'WRONG'
            return result
        bad=exercise(wrong,mode)
        assert bad['exact']==good['exact']-1
        assert bad['records'][-1]['input_hash']!=good['records'][-1]['input_hash']
        assert compare(good,good)['first']['complete']
        try:
            compare(good,bad)
        except ValueError:
            pass
        else:
            raise AssertionError('Mismatched history was accepted')
    print('Offline self-test passed. Three conditions. No model was queried.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    parser.add_argument('--compare',nargs=2,type=Path,metavar=('FIRST','SECOND'))
    parser.add_argument('--model')
    parser.add_argument('--declarations', type=int, choices=[10,12],default=12)
    parser.add_argument('--studio-fixture', action='store_true',help='Add inert declarations, fixed seed and effort none. Only use on supporting servers.')
    parser.add_argument('--mode',choices=['plain','return','edit'],default='return')
    parser.add_argument('--out',type=Path)
    parser.add_argument('--rows',type=int,default=120)
    parser.add_argument('--seed',type=int,default=71041)
    parser.add_argument('--max-tokens',type=int,default=768)
    args=parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without optimization")
    if args.compare:
        if args.port or args.model or args.out:
            parser.error('Use --compare with two local result files only.')
        print(json.dumps(compare(*(json.loads(p.read_bytes()) for p in args.compare)),indent=2))
        return
    if args.port is None and not args.model and not args.out:
        return self_test()
    if not args.port or not args.model or not args.out or not 1<=args.max_tokens<=4096:
        parser.error('Provide --port, --model and a fresh --out. Use 1 to 4096 output tokens.')
    if args.out.exists():
        parser.error('Choose an unused output file.')
    run=exercise(local(args.port,args.model,args.max_tokens,args.studio_fixture,args.declarations),args.mode,args.rows,args.seed)
    run.update(model=args.model,max_tokens=args.max_tokens,studio_fixture=args.studio_fixture,declarations=args.declarations if args.studio_fixture else 0)
    with args.out.open('x',encoding='utf8') as dest:
        json.dump(run,dest,indent=2)
    print(run['exact'],'of',len(run['records']),'exact in',run['elapsed_ms'],'ms')


if __name__=='__main__':
    main()
