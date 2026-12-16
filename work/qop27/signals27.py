"""Separate first actions, visible text without execution, malformed syntax and evidence-order mistakes."""
from pathlib import Path
import json,re,collections
def isolate(root):
    results={}
    for tag in ['original','complete','final']:
        jobs=collections.defaultdict(dict)
        for i in range(3):
            obj=json.loads((root/'transfer'/(str(i)+tag+'.json')).read_bytes())
            for r in obj['rows']:jobs[r['id']][r['mode']]=r
        labels={}
        for k,g in jobs.items():
            if 'lookup' not in g:continue
            x=g['lookup'];f=x['first'];msg=x['calls'][0]['text'];a=g['local-first'];b=g['public-first']
            # Read-only lexical flags, not a claim about hidden intent or token-level parser behavior.
            labels[k]=dict(no_execution=not f,marker=not f and '<tool_call>'in msg,
                narration=not f and bool(re.search(r"(?i)(let me|i.ll|i will).{0,22}(search|look|check|find)",msg)),
                result_language=not f and bool(re.search(r"(?i)no (results|files|records|match)|couldn.t find|wasn.t able to find|did not find|i found",msg)),
                missed_end=x['stop']in ['length','incomplete','deadline','budget'],errors=sum(not v['valid']for v in x['actions']),
                correct_source_bad_answer=x['observed']and not x['success'],
                tight_format=x['flexible']and not x['success'],
                positive_then_rival=x['observed']and x['rival_only'],
                exactly_once=len(x['actions'])==1 and x['success'],
                grade_change=a['success']!=b['success'],
                follows_newest=a['rival_only']and b['success']if x['target']==0 else b['rival_only']and a['success'],
                wrong_both=a['rival_only']and b['rival_only'])
        results[tag]=dict(by_case=labels,summary={k:sum(ob[k]for ob in labels.values()) for k in next(iter(labels.values()))})
    return dict(rows=results,scope='Descriptions of visible first replies without accepted calls. Text markers may indicate an invalid format. They cannot distinguish model syntax errors from the application parser. A repeated source error is identified by the actual rival value in both record orders.')
if __name__=='__main__':
    from base27 import OUT,save
    z=isolate(OUT);save(OUT/'signals.json',z)
    print({k:v['summary']for k,v in z['rows'].items()})
