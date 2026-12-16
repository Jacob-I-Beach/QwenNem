"""Predict stalled retrieval on the ordinary N and X adaptive attempts, without any new intervention."""
from base25 import *
F=OUT/'adaptive'
def predict():
    assert not (H/'adapt-records').exists()
    rule=('Flag only an unchanged source packet and unchanged link set after source or discovery use within the existing eligibility window. '
          'Ignore a revision word alone. Count one hit per attempt. On the two ordinary adaptive copies, test if it flags both deadlines and expense '
          '(at least 25 tool calls OR deadline), with fewer inexpensive false alarms than the broader existing post-source condition. If neither copy stalls, the sensitivity is unknown. '
          'The ordinary attempts are paired descriptions of eight questions. No agent sees this flag. No hypothetical answers or timings count as actual outcomes.')
    print(freeze(F/'shadow-plan.json',dict(rule=rule,driver=sha(H/'shadow25.py'),plan=sha(F/'protocol.json'),discovery=sha(OUT/'results.json'))))
def evaluate():
    p=read(F/'shadow-plan.json')
    assert sha(H/'shadow25.py')==p['driver']and sha(F/'protocol.json')==p['plan']
    arms=read(F/'data.json')['data']
    items={}
    for t,s in arms.items():
        if t=='99N'or t[-1]not in 'NX':continue
        e,=s['events'];ops=sum(x['event']=='call'for x in e['trace'])
        signals=[u['selection']for u in e['views']if u['selection']['eligible']]
        flag=next((u for u in signals if 'no new source or link after a read'in u['reason']),None)
        items[t]=dict(broad=bool(signals),stalled=bool(flag),elapsed=flag['at']if flag else None,tool_calls=ops,deadline=e['stop']=='deadline',expensive=ops>=25 or e['stop']=='deadline')
    tests={}
    for y in ['deadline','expensive']:
        tests[y]={}
        for x in ['broad','stalled']:
            tests[y][x]=dict(detected=[t for t,v in items.items()if v[x]and v[y]],missed=[t for t,v in items.items()if not v[x]and v[y]],
                  false_alarms=[t for t,v in items.items()if v[x]and not v[y]])
    save(F/'shadow.json',dict(rows=items,outcomes=tests));print(tests)
if __name__=='__main__':
    if '--score'in sys.argv:evaluate()
    else:predict()
