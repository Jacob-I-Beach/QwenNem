"""Select handoff records using the exact retrieval logic evaluated in the desktop study."""
import re

ID=re.compile('\\b[A-Z]{2}-\\d{5,6}\\b')
QUOTED=re.compile('"([^"\\n]{3,64})"')
HEADER=re.compile('^\\[([A-Z]{2}-\\d{5,6})\\]')

def retrieve(text,question,aliases):
    rows=[line for line in text.splitlines() if HEADER.match(line)]
    seeds={x.casefold() for x in QUOTED.findall(question)}
    selected={i for i,l in enumerate(rows) if any(t in {q.casefold() for q in QUOTED.findall(l)} for t in seeds)}
    rid=[set(ID.findall(l[HEADER.match(l).end():])) for l in rows]
    strings=[{s.casefold() for s in QUOTED.findall(l)} for l in rows]
    for _ in range(5):
        ids=set().union(*(rid[i] for i in selected));qs=set().union(*(strings[i] for i in selected)) if aliases else set()
        nxt={i for i in range(len(rows)) if rid[i]&ids or strings[i]&qs}
        if not nxt-selected:break
        selected|=nxt
    ls=[rows[i] for i in sorted(selected)]
    return "Collected handoff records\n"+"\n".join(ls)+"\n\n"+question,[HEADER.match(x)[1] for x in ls],len(rows)
