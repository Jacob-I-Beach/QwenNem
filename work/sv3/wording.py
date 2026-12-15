"""Post-hoc sentence extraction for review only. No automatic changes to the app or original grades."""
from fresh import *
import re
def candidate(goal,draft):
    if 'one sentence only' not in goal.lower():return
    requests=re.findall(r'“([^”]+)”',goal)
    if len(requests)!=1:return
    words=lambda s:re.findall(r"[a-z0-9']+",s.lower())
    terms=set(words(requests[0])[1:]) - set('to the a an of and with in on by at for'.split())
    matches=[]
    for quoted in re.findall(r'["“]([^"”\n]+)["”]',draft):
        for sentence in re.split(r'(?<=[.!?])\s+',quoted):
            if not sentence.endswith('?') or not terms<=set(words(sentence)):continue
            if any(w in words(sentence) for w in ("never","don't","not","cannot","instead","except","unless")):continue
            matches.append(sentence)
    if len(matches)==1:return matches[0]
def run():
    rows=[]
    for policy in 'AFS':
        i='10'+policy;r=load(HERE/'receipts'/(i+'.json'));goal=r['trial']['prompt']
        for label,draft in [('draft',r['flags'].get('draft','')),('final',r['final'])]:
            rows.append(dict(id=i,point=label,candidate=candidate(goal,draft)))
    save(OUT/'wording-review.json',dict(scope='Post-hoc presentation diagnostic on one invitation family. Matching words cannot establish meaning or tone. A human or independent reviewer should check the result. Duplicated drafts are not independent trials. No grade changes.',cases=rows))
    print(rows)
if __name__=='__main__':run()
