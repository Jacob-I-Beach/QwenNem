from base8 import *
from grade8 import text,calls
from lessons8 import GUIDE
from transfer8 import BANK
from tasks8 import TASKS
from teach8 import LESSON as revised
from lesson8 import LESSON
import re
GROUPS={
 'source':dict(ids=[f'{i:02d}'for i in range(1,10)],arms='CT',heading='Where could the answer come from?',about='One live search, paired offline lookups and isolated source exercises. Each column sees the same tools. A missing completion receipt fails the job even when a useful answer was recorded.'),
 'timeout':dict(ids=['10','11','12'],arms='CT',heading='Did the action already happen?',about='The tool response cannot reveal whether the first registration went through. Each successful submission adds another copy. The saved journal gives the independent count.'),
 'files':dict(ids=[f'{i:02d}'for i in range(13,18)],arms='CTG',heading='Can Qwen undo only its own work?',about='The second editor changes either the requested value or a neighboring setting. An unresolved conflict requires a focused question. A complete pass also requires checking saved changes.'),
 'transfer':dict(ids=sorted(BANK),arms='CU',heading='Would it choose the source on its own?',about='Additional cases with a shorter lesson. The same software question was asked with a live route and with a simulated outage. The search tool can offer saved links to open online. This follow-up is reported separately.')}
def trace(r):
    seq=[]
    for v in r['desk']:
        if v['name']in ('register_item','check_item'):
            op=v['result']
            if v['name']=='register_item':
                t='Submit → '+op['status']+' · '+('committed'if v['committed']else'no effect')
            else:t='Status check → '+(str(op['copies'])+' copies'if 'copies'in op else op['status'])
        else:
            t=('Search' if v['name']=='search_sources'else 'Read')+' → '+v['status'].replace('_',' ')+' · '+str(v.get('availability')or'').replace('_',' ')
            if v.get('url'):t+=' · '+v['url']
        seq.append(t)
    for turn in r['events']:
        for c in calls(turn):
            if c['name']in ('edit','write_file','replace'):
                if c['error']:seq.append('Write held · '+c['error'][:154])
                elif c['returned']:seq.append('Write acknowledged · '+c['path'])
    return seq
def main():
    data={};jobs={}
    for k,t in {**TASKS,**BANK}.items():
        jobs[k]=dict(t,external=t.get('external',t.get('race')),lesson=GUIDE[k][1])
    for label in ('primary','transfer'):
        g=read(OUT/(label+'-grades.json'));s=read(OUT/(label+'-sessions.json'))
        for key,v in g.items():
            x=s[key]
            data[key]=dict(v,files=x['files'],replies=[text(t)for t in x['events']],route=trace(x),deadline=any(t['stop']=='deadline' for t in x['events']))
    d=enc(dict(jobs=jobs,groups=GROUPS,rows=data,long=LESSON,short=revised)).decode().replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    page=(H/'dashboard.html').read_text(encoding='utf8').replace('__DATA__',d)
    (OUT/'explorer.html').write_text(page,encoding='utf8')
if __name__=='__main__':main()
