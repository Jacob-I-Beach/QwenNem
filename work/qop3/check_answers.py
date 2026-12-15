from structure import *
from pathlib import Path
import json,hashlib,collections
def keyid(key,answer):return digest(compact([key,answer]).encode())[:12]
def content(root):
    x={}
    for arm in ARMS:
        p=root/arm/'observations.json'
        if not p.exists():continue
        entries=read(p)[1:]
        for e in entries:
            i=keyid(e['key'],e['answer'])
            info=dict(case=e['key'],body=e['answer'],finish=e['finish'],normalized=label(e['key'],e['answer'],e['finish']))
            if i in x:assert x[i]==info
            x[i]=info
    return x
if __name__=='__main__':
    x=content(HOME/'runs'/sys.argv[1])
    for i,y in sorted(x.items()):
        if y['finish']=='length':continue
        print(i,y['case'],int(y['normalized']),repr(y['body'])[:219])
    print('unique',len(x),'cuts',sum(r['finish']=='length'for r in x.values()))
