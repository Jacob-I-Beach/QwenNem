"""Data access and ordinary-text token accounting. Gold fields remain outside document text."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
import base64
import hashlib
import json
import re

import tiktoken


ROOT=Path(__file__).resolve().parent
INPUT=ROOT/'inputs'
RESULT=ROOT/'results'
CACHE=ROOT/'cache'
PATTERN=r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?[\p{L}\p{M}]+|\p{N}| ?[^\s\p{L}\p{M}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+"


def H(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()


def tokenizer():
    with (INPUT/'tiktoken.model').open('rb') as f:
        ranks={base64.b64decode(k):int(i) for k,i in (x.split() for x in f if x.strip())}
    enc=tiktoken.Encoding(name='qwen4-text',pat_str=PATTERN,mergeable_ranks=ranks,special_tokens={})
    assert enc.encode_ordinary('Write a Python function')==[7734,264,12654,709]
    return enc


@dataclass
class Unit:
    display:str
    semantic:str
    group:int
    date:str
    gold:bool


@dataclass
class Case:
    id:str
    question:str
    query:str
    group:str
    split:str
    answers:list
    docs:list


def longmem():
    rows=json.loads((INPUT/'longmem.json').read_text(encoding='utf-8'))
    cases=[]; exclusions=Counter()
    for row in rows:
        if row['question_id'].endswith('_abs'):
            exclusions['abstention']+=1; continue
        docs=[]
        for group,(day,turns) in enumerate(zip(row['haystack_dates'],row['haystack_sessions'],strict=True)):
            for t in turns:
                content=t['content'].strip()
                docs.append(Unit(f"[{day}] {t['role']}: {content}\n\n",content,group,day,bool(t.get('has_answer',False))))
        if not any(d.gold for d in docs):
            exclusions['no_gold_turn']+=1; continue
        q=row['question']; query=f"{q} (Question date: {row['question_date']})"
        cases.append(Case(row['question_id'],q,query,row['question_type'],'test',[str(row['answer'])],docs))
    groups=defaultdict(list)
    for c in cases: groups[c.group].append(c)
    for items in groups.values():
        for c in sorted(items,key=lambda c:H('split|'+c.id))[:round(.4*len(items))]: c.split='fit'
    return cases,dict(exclusions)


def music_rows():
    with (INPUT/'musique.jsonl').open(encoding='utf-8') as f: return [json.loads(l) for l in f if l.strip()]


def music(limit=240,offset=0):
    rows=sorted((r for r in music_rows() if r['answerable']),key=lambda r:H('transfer|'+r['id']))[offset:offset+limit]
    cases=[]
    for r in rows:
        docs=[]
        for i,p in enumerate(r['paragraphs']):
            s=p['title'].strip()+'\n'+p['paragraph_text'].strip()
            docs.append(Unit(s+'\n\n',s,i,'',p['is_supporting']))
        cases.append(Case(r['id'],r['question'],r['question'],r['id'].split('__')[0],'transfer',[r['answer']]+r['answer_aliases'],docs))
    return cases,{}


def dataset(name):
    if name=='mem': return longmem()
    if name=='music': return music()
    if name=='audit': return music(offset=240)
    raise ValueError(name)


def dump(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.partial')
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8'); tmp.replace(path)
