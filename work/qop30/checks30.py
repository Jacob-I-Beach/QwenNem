"""Post hoc flag-only checks. Neither a live repair nor a fresh test."""
from pathlib import Path
import re,json,datetime,calendar,statistics
def issues(case,reply):
    findings=[]
    days='|'.join(calendar.day_name);months='|'.join(calendar.month_name[1:])
    for day,month,num,year in re.findall(r'(?i)\b('+days+r'),?\s+('+months+r')\s+(\d{1,2}),?\s+([12]\d{3})\b',reply):
        try:
            d=datetime.date(int(year),list(calendar.month_name).index(month.title()),int(num))
            actual=calendar.day_name[d.weekday()]
        except ValueError:actual='invalid date'
        if day.title()!=actual:findings.append(dict(check='weekday',claimed=day,expected=actual))
    programs={n:body for n,body in case['files'].items()if n.endswith('.py')}
    if len(programs)==1:
        f,code=next(iter(programs.items()))
        for n in re.findall(r'(?i)\bline\s+(\d{1,6})\b',reply):
            if not 1<=int(n)<=len(code.splitlines()):
                findings.append(dict(check='source line exists',file=f,claimed=n,total_lines=len(code.splitlines())))
    return findings
def check(root):
    load=lambda k:json.loads((root/k).read_bytes())
    jobs=load('projects.json');ev=load('evidence.json')
    flags={}
    for key,row in ev.items():
        verdict=[q for e in row['attempt']['turns']for q in issues(jobs[key[:2]],e['answer'])]
        if verdict:flags[key]=verdict
    totals={}
    for tag in 'GJKL':
        selected=[k for k in flags if k[-1]==tag]
        totals[tag]=dict(flagged=selected,otherwise_correct=sum(ev[k]['grade']['delivered']for k in selected))
    return dict(flags=flags,by_arm=totals,scope='Designed after inspecting the failures. These inexpensive checks only flag conflicts. They do not know the right full answer, address a timeout, prove transfer or automatically fix anything.')
if __name__=='__main__':
    from common30 import OUT,save
    d=check(OUT);save(OUT/'hindsight.json',d);print(d['by_arm'])
