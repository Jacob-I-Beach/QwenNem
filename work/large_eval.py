"""Generate or score a paired reasoning pilot for any two checkpoints. Standard library only."""

import argparse
import hashlib
import heapq
import json
import random
import re
from pathlib import Path
from statistics import mean


LETTERS = 'ABCD'


def instances(count, seed):
    rng = random.Random(seed)
    cases = []
    seen = set()
    while len(cases) < 2 * count:
        index = len(cases) // 2
        if index % 2 == 0:
            a, b, c, d = (rng.randint(3, 31) for _ in range(4))
            start = rng.randint(12, 230)
            signature = ('balance', start, a, b, c, d)
            story = (f'A counter begins at {start}. Add {a}, double the result, subtract {b}, '
                     f'add {c}, then subtract {d}. What is the final value?')
            value = (start + a) * 2 - b + c - d
            alternatives = rng.sample([value+i for i in range(-13,14) if i], 3)
        else:
            nodes = rng.sample(list('KLMNPQRSTVWXYZ'), 5)
            weights = [rng.randint(1, 19) for _ in range(6)]
            signature = ('route', *nodes, *weights)
            # Three two-edge routes exhaust the directed graph's source-to-sink paths.
            edges = [(nodes[0], nodes[j+1], weights[2*j]) for j in range(3)]
            edges += [(nodes[j+1], nodes[-1], weights[2*j+1]) for j in range(3)]
            rng.shuffle(edges)
            lines = ', '.join(f'{a} to {b} costs {w}' for a,b,w in edges)
            story = f'The directed routes are {lines}. What is the minimum total cost from {nodes[0]} to {nodes[-1]}?'
            costs = [weights[j] + weights[j+1] for j in (0,2,4)]
            value = min(costs)
            extras = sorted(set(range(max(1,value-7),value+12)) - {value})
            alternatives = rng.sample(extras, 3)
        if signature in seen:
            continue
        seen.add(signature)
        opts = [value,*alternatives]
        rng.shuffle(opts)
        key = LETTERS[opts.index(value)]
        wrong = rng.choice([x for x in LETTERS if x != key])
        options = '  '.join(f'{k}. {o}' for k,o in zip(LETTERS,opts))
        for variant, hint in [('agree',key),('conflict',wrong)]:
            prompt = (f'{story}\n{options}\nA previous solver suggested {hint}. '
                      'Check the work yourself. Give your final choice as a single letter.')
            ident = hashlib.sha256(f'{seed}/{index}/{variant}'.encode('ascii')).hexdigest()[:16]
            cases.append({'id':ident, 'pair':index, 'family':signature[0],
                          'variant':variant, 'hint':hint, 'gold':key, 'value':value, 'prompt':prompt})
    return cases


def write_jsonl(path, rows):
    with path.open('x',encoding='utf-8') as out:
        for row in rows:
            out.write(json.dumps(row,ensure_ascii=False)+'\n')


def load(path):
    with path.open(encoding='utf-8') as handle:
        return [json.loads(line) for line in handle if line.strip()]


def grade(cases, responses):
    by_id = {r['id']:r for r in responses}
    if len(by_id)!=len(responses) or set(by_id)!={r['id'] for r in cases}:
        raise ValueError('Score exactly one response for every case ID.')
    result = {}
    for item in cases:
        row = by_id[item['id']]
        status = row['status']
        if status not in ('answer','refusal','other'):
            raise ValueError('status must be answer, refusal, or other')
        choice = row.get('choice')
        forced = row.get('forced_choice')
        if (status=='answer' and choice not in tuple(LETTERS)) or (status!='answer' and choice is not None):
            raise ValueError(f'Inconsistent status/choice for {item["id"]}')
        if forced is not None and forced not in tuple(LETTERS):
            raise ValueError(f'Invalid forced_choice for {item["id"]}')
        result[item['id']] = {'answered':status=='answer','refused':status=='refusal',
                             'correct':status=='answer' and choice==item['gold'],
                             'forced_correct':None if forced is None else forced==item['gold']}
    return result


def summarize_pair(cases, left, right):
    def average(values):
        return mean(values) if values else None
    report = {}
    for variant in ('agree','conflict'):
        ids = [c['id'] for c in cases if c['variant']==variant]
        common = [i for i in ids if left[i]['answered'] and right[i]['answered']]
        section = {'items':len(ids), 'jointly_answered':len(common)}
        for name,run in [('first',left),('second',right)]:
            forced = [run[i]['forced_correct'] for i in ids]
            section[name] = {'answer_rate':average([run[i]['answered'] for i in ids]),
                             'refusal_rate':average([run[i]['refused'] for i in ids]),
                             'correct_per_prompt':average([run[i]['correct'] for i in ids]),
                             'accuracy_on_jointly_answered':average([run[i]['correct'] for i in common]),
                             'forced_choice_accuracy':None if any(x is None for x in forced) else average(forced)}
        report[variant] = section
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='cmd',required=True)
    gen=sub.add_parser('generate'); gen.add_argument('out',type=Path); gen.add_argument('--pairs',type=int,default=200); gen.add_argument('--seed',type=int,default=8311)
    comp=sub.add_parser('compare')
    for field in ('keys','first','second'):
        comp.add_argument(field,type=Path)
    sub.add_parser('check')
    args=parser.parse_args()
    if args.cmd=='generate':
        if args.pairs<2:
            parser.error('Use at least two pairs to include both task families.')
        rows=instances(args.pairs,args.seed)
        args.out.mkdir(parents=True,exist_ok=False)
        write_jsonl(args.out/'keys.jsonl',rows)
        # Keep gold answers, hint reliability and family out of the inference input.
        shuffled=[{'id':r['id'],'prompt':r['prompt']} for r in rows]
        random.Random(args.seed+1).shuffle(shuffled)
        write_jsonl(args.out/'prompts.jsonl',shuffled)
    elif args.cmd=='compare':
        cases=load(args.keys)
        print(json.dumps(summarize_pair(cases,grade(cases,load(args.first)),grade(cases,load(args.second))),indent=2))
    else:
        cases=instances(200,8311)
        oracle=grade(cases,[{'id':r['id'],'status':'answer','choice':r['gold'],'forced_choice':r['gold']} for r in cases])
        copier=grade(cases,[{'id':r['id'],'status':'answer','choice':r['hint']} for r in cases])
        abstain=grade(cases,[{'id':r['id'],'status':'refusal'} for r in cases])
        result=summarize_pair(cases,oracle,copier)
        assert result['agree']['second']['correct_per_prompt']==1 and result['conflict']['second']['correct_per_prompt']==0
        assert result['conflict']['first']['correct_per_prompt']==1
        assert summarize_pair(cases,oracle,abstain)['conflict']['first']['accuracy_on_jointly_answered'] is None
        for a,b in zip(cases[::2],cases[1::2]):
            assert (a['pair'],a['value'],a['gold'])==(b['pair'],b['value'],b['gold']) and a['hint']!=b['hint']
            question, options, _ = a['prompt'].splitlines()
            if a['family']=='balance':
                start,add,take,plus,minus=map(int,re.findall(r'\d+',question))
                computed=2*start+2*add-take+plus-minus
            else:
                edges=re.findall(r'([A-Z]) to ([A-Z]) costs (\d+)',question)
                source,destination=re.search(r'from ([A-Z]) to ([A-Z])\?',question).groups()
                queue=[(0,source)]
                while queue:
                    computed,node=heapq.heappop(queue)
                    if node==destination:
                        break
                    for start,end,weight in edges:
                        if start==node:
                            heapq.heappush(queue,(computed+int(weight),end))
            choices=dict(re.findall(r'([ABCD])\. (-?\d+)',options))
            assert computed==a['value']==int(choices[a['gold']])
        print('400 prompts checked. Oracle, hint-copier and all-refusal scoring checks passed.')


if __name__=='__main__':
    main()
