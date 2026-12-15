"""Derive narrow development cases after the score was frozen. No model, teacher or user preference calls."""
from datetime import datetime, timedelta
from pathlib import Path
import json, hashlib
from recheck import width, read, decode, compact
def derive():
    results = {}
    for letter in ('a','b'):
        first = letter == 'a'
        key = lambda topic: topic + '-' + letter
        song = min(623-62, 566-62 if first else 566) // 24
        results[key('concert')] = ([song,song>=22,22*24+62], 'Subtract setup once from every limit whose terms include it. Check one song beyond the proposed maximum.',
            'The two song budgets are 561 and '+('504' if first else '566')+' seconds. The smaller budget fits '+str(song)+' songs. Twenty-two together with setup take 590 seconds.')
        limit = 9
        versions = [(3,'R1',6),(9,'R2',3),(10,'R3',5)]
        selected = [v for v in versions if v[0] < limit or (first and v[0]==limit)]
        results[key('amendment')] = (list(selected[-1][1:]),'Separate strict from inclusive time cutoffs. Exclude undated copies before choosing the newest eligible record.',
            'April 9 '+('qualifies under the inclusive wording, so R2 assigns bay 3.' if first else 'is excluded under the strict wording, so the newest eligible record is R1 assigning bay 6.'))
        h,g = 48-5,31 if first else 31-4
        results[key('inventory')] = ([h-6,g+6,h+g],'Deduct returns only on gross ledgers. Reconcile the total before and after the internal movement.',
            'Before the transfer H holds 43 and G holds '+str(g)+'. Moving six to G leaves the combined total at '+str(h+g)+'.')
        gap = 4 if first else 7
        arrival = datetime(2026,1,1,13,36)+timedelta(minutes=9+13)
        for minute in (1,3,9,15):
            train = arrival.replace(hour=14,minute=minute)
            close = train - timedelta(minutes=gap)
            if arrival <= close: break
        slack = int((close-arrival).total_seconds()//60)
        results[key('transfer')] = ([train.strftime('%H:%M'),slack],'Compare platform arrival with boarding close for each departure in order. Measure spare time to that close.',
            'The platform is reached at 13:58. The first eligible departure closes at '+close.strftime('%H:%M')+', leaving '+str(slack)+' minute'+('' if slack==1 else 's')+'.')
        indexed = [(2,5),(3,4),(4,2),(5,7),(6,5)]
        ys = []
        for index,num in indexed:
            if num < 5 or (num == 5 and not first): ys.append(index+num)
        results[key('python')] = ([ys,sum(ys),len(set(ys))],'Slice first. Assign all indices before filtering so discarded elements still take an index.',
            'The five indexed elements are (2,5), (3,4), (4,2), (5,7) and (6,5). The qualifying sums in order are '+', '.join(map(str,ys))+'.')
        space = 3+6+(0 if first else 2)
        results[key('allocation')] = ([space,space>=10,10-min(10,space)],'Filter eligible bins before adding their free capacity. Distinguish unused space from books that cannot fit.',
            'Red has three empty places and green has six. '+('Only these two qualify, so one book remains.' if first else 'Blue adds two places, so all ten books fit.'))
    return results

def build():
    rows = read(width/'answers.json')
    protocol = read(width/'protocol.json')
    arms = protocol['models'][:-1]
    assert len(arms)==5
    records = []
    for k,(expected,rule,evidence) in sorted(derive().items()):
        assert compact(expected)==compact(protocol['reference'][k])
        observed = {}
        for mode in arms:
            r, = [v for v in rows if v['arm']==mode and v['key']==k]
            observed[mode] = dict(correct_after_simple_cleanup=(r['finish']=='stop' and compact(decode(r['answer'],True))==compact(expected)),
                exact=r['grade']['exact'],finish=r['finish'],answer_sha256=hashlib.sha256(r['answer'].encode()).hexdigest())
        successes = {m for m in arms if observed[m]['correct_after_simple_cleanup']}
        if 'base' in successes and 'k12' not in successes: role='retain_native'
        elif 'base' not in successes and 'k12' in successes: role='verify_wider_correction'
        elif not successes: role='no_pass'
        else: role='paired_control'
        records.append(dict(case=k,family=k[:-2],contrast=k[:-1]+('a' if k[-1]=='b' else 'b'),role=role,
            input=protocol['inputs'][k],expected=expected,criterion=rule,check=evidence,observations=observed))
    counts={role:sum(r['role']==role for r in records) for role in ('verify_wider_correction','retain_native','no_pass','paired_control')}
    assert list(counts.values()) == [2,1,6,3]
    report=dict(scope='Development only. Derived after reviewing results. Six exposed contrast families, all excluded from fresh evaluation. Never supply the checks or target values to the candidate. Group each family in one split. No training or human ratings.',
      source='Synthetic width study. Classroom checks written by Codex, independently computed against the frozen answers. Strict format and retrospective value matching are separate. A cutoff may explain a missing answer. The same mistake across widths does not prove a knowledge gap.',
      controls='A wider success still needs independent reproduction with reasoning enabled, matched time, and an ordinary eight-expert retry control. Preserve the native wins. A fresh test needs different families.',
      answers_sha256=hashlib.sha256((width/'answers.json').read_bytes()).hexdigest(),counts=counts,records=records)
    path=width/'development-candidates.json'
    if path.exists(): assert read(path)==report
    else: path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Checked all annotated development records.', counts)
if __name__=='__main__':
    build()
