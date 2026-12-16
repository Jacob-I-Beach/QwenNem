"""Paired menu-order changes on the original, exposed subjects."""
from pathlib import Path
import collections,json,hashlib
def score(root):
    read=lambda n:json.loads((root/n).read_bytes())
    bank=read('test-inputs.json')['subjects']
    info=read('menu-plan.json')
    answers={}
    for t in ['r3','upper','r4']:
        original={}
        for i in range(3):
            a=read(f'transfer/{i}{t}.json')
            original.update({(v['id'],v['mode']):v for v in a['rows']})
        name=read(f'menu/{t}.json')
        assert name['mask']==a['mask']and name['config']['variant']==t and name['config']['policy']['frozen']
        allrows=name['rows'];assert len(allrows)==216
        calls=[name['warm']]+[c for v in allrows for c in v['calls']]
        for c,u in zip(calls,name['usage'],strict=True):
            assert c['prompt']==u['prompt_tokens']and c['completion']==u['completion_tokens']
        flipped={(v['id'],v['mode']):v for v in allrows[:192]}
        assert len(flipped)==192
        repeats=allrows[192:]
        assert {v['id']for v in repeats}==set(info['repeats'])
        def same(x,y):
            return all(x[k]==y[k]for k in ['answer','stop','actions','calls'])
        stable=sum(same(original[v['id'],v['mode']],v)for v in repeats)
        assert all(v['calls'][0]['body']==original[v['id'],v['mode']]['calls'][0]['body']for v in repeats)
        modes={}
        for m in ['target-first','target-last','lookup']:
            real='exact'if m=='lookup'else'direct'
            table={};stats=collections.Counter()
            for k,c in bank.items():
                new=flipped[k,m];old=original[k,m]
                assert old['calls'][0]['body']!=new['calls'][0]['body']
                target=['search_notes','search_sources'][c['target']]
                first,second=(old,new)if c['tools'][0]['function']['name']==target else (new,old)
                stats['first']+=first[real]
                stats['second']+=second[real]
                stats['first_only']+=first[real]and not second[real]
                stats['second_only']+=second[real]and not first[real]
                stats['both']+=first[real]and second[real]
                stats['neither']+=not(first[real]or second[real])
                stats['changed_answer']+=first['answer']!=second['answer']
                stats['first_right_1']+=first['first_right']
                stats['first_right_2']+=second['first_right']
                stats['switched_tool']+=first['first']!=second['first']
                table[k]=[first[real],second[real]]
            modes[m]=dict(counts=dict(stats),paired=table)
        matrix=[]
        for j in [0,1]:
            passed={k for k in bank if all(modes[m]['paired'][k][j]for m in ['target-first','target-last'])}
            matrix.append(passed)
        answers[t]=dict(stable=stable,repeats=len(repeats),modes=modes,
              receipt_pair_first=len(matrix[0]),receipt_pair_second=len(matrix[1]),first_only=sorted(matrix[0]-matrix[1]),
              second_only=sorted(matrix[1]-matrix[0]),all_four=sorted(matrix[0]&matrix[1]))
    return dict(by_arm=answers,scope='Within each subject, compare a menu that lists the desired source first with a menu that lists it second. Each was run once with both orders of source receipts and once starting with neither record. The repeats use the original menu. First and second here always describe the menu and target-first / target-last describe the position of the correct record in the tool history. The original order was tested before the reversal. A single small study is not an equivalence test.')
if __name__=='__main__':
    from base28 import OUT,save
    result=score(OUT);save(OUT/'menu-results.json',result)
    for t,x in result['by_arm'].items():print(t,x['stable'],x['receipt_pair_first'],x['receipt_pair_second'],len(x['all_four']),x['modes']['lookup']['counts'])
