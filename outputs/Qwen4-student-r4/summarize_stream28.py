"""Non-interpretative counters on synthetic streaming trials. No hidden text or proposed draft arguments."""
from pathlib import Path
import json
def analyze(root):
    read=lambda n:json.loads((root/n).read_bytes())
    keys=read('stream-plan.json')['rows'];r={}
    for tag in ['base','r3','r4']:
        result=read(f'stream/{tag}.json')
        assert len(result['rows'])==len(result['ledger'])==len(keys)
        by={}
        for row,entry,usage in zip(result['rows'],keys,result['ledger']):
            assert row['id']==entry['id'] and row['usage']['completion_tokens']==usage['completion_tokens']
            p=row['parser'];d=row['thinking'];v=row['visible']
            expected=['search_notes','search_sources'][entry['target']]
            valid=any(a['valid']and a['name']==expected for a in row['ops'])
            batches_ok=valid if entry['must_act'] else row['success']
            assert (not row['ops'] or len(row['ops'])==p['separated'])
            by[row['id']]=dict(group=entry['group'],required=entry['must_act'],passed=row['success'],
             group_ok=batches_ok,only_required=bool(batches_ok and len(row['ops'])==int(entry['must_act'])),
             multiple_calls=len(row['ops'])>1,returns_repeated=len({a['receipt']for a in row['ops']})<len(row['ops']),
             op_count=len(row['ops']),completed_call=bool(row['ops']),proper_tool=bool(row['ops']and row['ops'][0]['valid']and row['ops'][0]['name']==['search_notes','search_sources'][entry['target']]),
             held_action=bool(row['deltas']and not row['ops']),multiple_intents=d['intent']>=2,threefold_eight=d['max_repeats']>=3,
             draft=bool(p['draft_open']),draft_and_call=bool(p['draft_open']and row['ops']),
             draft_without_call=bool(p['draft_open']and not row['ops']),appearance_in_answer=bool(p['visible_open']),
             new_parser_differs=not p['same'],repeated_but_delivered=bool(d['max_repeats']>=3 and row['success']),
             plan_without_call=bool(entry['must_act']and not row['ops']and (v['intent']or d['intent'])),
             unfinished=row['stop']=='length',seconds=row['seconds'],tokens=usage['completion_tokens'])
        def summarize(keys):
            return dict(n=len(keys),**{k:sum(by[i][k]for i in keys)for k in by['0']if k!='group'})
        r[tag]=dict(rows=by,all=summarize(list(by)),required=summarize([k for k in by if by[k]['required']]),pure=summarize([k for k in by if by[k]['group']=='ordinary lookup']))
    return dict(counts=r,scope='First decisions in 10 synthetic Extra High streaming jobs, including two deliberate syntax or tool wording cues and two self-contained controls. An accepted first operation is not a finished answer. A repeated eight-word span or a planning phrase is descriptive, not a failure. No private conversation or reasoning text is used as a demonstration.')
if __name__=='__main__':
    from base28 import OUT,save
    result=analyze(OUT);save(OUT/'signals.json',result)
    for t,q in result['counts'].items():print(t,q['required'])
