"""Fixed local reader, evidence interventions, and paired prefix-cache microbenchmark."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import statistics
import string
import subprocess
import time

import requests

from corpus import INPUT, RESULT, H, music, music_rows, tokenizer, dump

SYSTEM=('Answer the question with the shortest correct name, date, number, or phrase. Use the notes as authoritative for this question, '
        'even if they differ from your prior knowledge. If there are no notes, use your own knowledge. If uncertain, answer unknown. Give only the answer.')


def norm(value):
    s=str(value).lower().translate(str.maketrans('','',string.punctuation)); return ' '.join(re.sub(r'\b(a|an|the)\b',' ',s).split())


def score(value,answers):
    pred=norm(value).split(); values=[]
    for a in answers:
        target=norm(a).split(); inter=sum((Counter(pred)&Counter(target)).values())
        f1=2*inter/(len(pred)+len(target)) if pred or target else 1.
        values.append((int(pred==target),f1))
    return {'em':max(s[0] for s in values),'f1':max(s[1] for s in values)}


def user_text(notes,question): return f'Notes:\n{notes}\nQuestion: {question}'


class Server:
    def __init__(self,scale='1.5b'):
        self.scale=scale

    def __enter__(self):
        with socket.socket() as s:
            s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
        self.url=f'http://127.0.0.1:{port}'; self.http=requests.Session(); self.http.trust_env=False
        exe=INPUT/'llama'/'llama-server.exe'; RESULT.mkdir(exist_ok=True)
        self.log=(RESULT/f'server-{port}.log').open('wb')
        model='reader.gguf' if self.scale=='1.5b' else 'qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf'
        self.proc=subprocess.Popen([str(exe),'-m',str(INPUT/model),'-ngl','99','-c','8192','-np','1','-t','4','--threads-batch','4',
                   '--host','127.0.0.1','--port',str(port),'--no-webui','--cache-ram','0'],stdout=self.log,stderr=subprocess.STDOUT,
                   creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(180):
                if self.proc.poll() is not None: raise RuntimeError(f'Reader exited; see {self.log.name}')
                try:
                    if self.http.get(self.url+'/health',timeout=2).ok: return self
                except requests.RequestException: pass
                time.sleep(.5)
            raise TimeoutError('Reader startup timed out')
        except BaseException:
            self.__exit__(None,None,None); raise

    def __exit__(self,*_):
        if self.proc.poll() is None:
            self.proc.terminate()
            try: self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired: self.proc.kill(); self.proc.wait()
        self.log.close(); self.http.close()

    def call(self,notes,question,cache=False,cap=48):
        user=user_text(notes,question)
        body={'model':'local','messages':[{'role':'system','content':SYSTEM},{'role':'user','content':user}],
              'temperature':0,'top_k':1,'max_tokens':cap,'seed':817,'cache_prompt':cache,'id_slot':0,'stream':False}
        start=time.perf_counter(); r=self.http.post(self.url+'/v1/chat/completions',json=body,timeout=120); r.raise_for_status(); d=r.json()
        choice=d['choices'][0]
        return {'prediction':choice['message']['content'].strip(),'usage':d.get('usage',{}),'timings':d.get('timings',{}),
                'stop':choice.get('finish_reason'),'wall_seconds':time.perf_counter()-start,'prompt_sha256':H(SYSTEM+'\n'+user)}


def read_lines(path):
    if not path.is_file(): return []
    with path.open(encoding='utf-8') as f: return [json.loads(x) for x in f if x.strip()]


def append(f,record):
    f.write(json.dumps(record,ensure_ascii=False,allow_nan=False)+'\n'); f.flush()


def qa(server,audit=False):
    cases,_=music(offset=240 if audit else 0); packet={r['id']:r for r in read_lines(RESULT/('audit.jsonl' if audit else 'music.jsonl'))}; suffix='-7b' if server.scale=='7b' else ''
    path=RESULT/(('reader-audit' if audit else 'reader-qa')+suffix+'.jsonl')
    done={(r['id'],r['condition']) for r in read_lines(path)}
    with path.open('a',encoding='utf-8') as f:
        for number,c in enumerate(cases if audit else cases[:96]):
            r=packet[c.id]; modes={'small':r['packets']['small'],'medium':r['packets']['medium'],'large':r['packets']['large'],'gold':r['gold'],'closed':[],'full':list(range(len(c.docs)))}
            if audit: modes={k:modes[k] for k in ('small','medium','large')}
            for name in sorted(modes,key=lambda k:H(c.id+'|'+k)):
                if (c.id,name) in done: continue
                notes=''.join(c.docs[i].display for i in modes[name]); result=server.call(notes,c.question)
                append(f,{'id':c.id,'condition':name,**result,**score(result['prediction'],c.answers)})
            if number%20==0: print('reader QA',number+1,flush=True)


def near(year,text,avoid=()):
    for delta in (7,-7,9,-9,5,-5,11,-11):
        y=str(int(year)+delta)
        if 1500<=int(y)<=2026 and y not in avoid and not re.search(r'\b'+y+r'\b',text): return y
    return None


def year_cases():
    selected=[]; counts=Counter()
    for r in sorted(music_rows(),key=lambda r:H('edit|'+r['id'])):
        y=r['answer']; q=r['question']; counts['all']+=1
        if not r['answerable'] or not re.fullmatch(r'(?:1[5-9]|20)\d\d',y): continue
        counts['year_answer']+=1
        if not re.search(r'\b(when|year|date)\b',q,re.I) or re.search(r'\b(before|after|between|earlier|later|decade|century|anniversary|difference|old)\b',q,re.I) or y in q: continue
        if any(norm(a)!=norm(y) for a in r['answer_aliases']): continue
        notes=''.join(p['title'].strip()+'\n'+p['paragraph_text'].strip()+'\n\n' for p in r['paragraphs'] if p['is_supporting'])
        if not re.search(r'\b'+y+r'\b',notes): continue
        counts['eligible_wording_and_literal']+=1
        distractors=sorted(set(re.findall(r'\b(?:1[5-9]|20)\d\d\b',notes))-{y},key=lambda d:H(r['id']+d))
        distractors=[d for d in distractors if d not in q]; new=near(y,notes+q)
        if not distractors or new is None: continue
        d=distractors[0]; placebo=near(d,notes+q,[new]);
        if placebo is None: continue
        selected.append((r['id'],q,y,new,{'original':notes,'target':re.sub(r'\b'+y+r'\b',new,notes),'placebo':re.sub(r'\b'+d+r'\b',placebo,notes),'closed':''}))
    counts['eligible']=len(selected); counts['selected']=min(48,len(selected)); return selected[:48],dict(counts)


def edits(server):
    cases,counts=year_cases(); dump(RESULT/'year-filter.json',counts)
    path=RESULT/('reader-years.jsonl' if server.scale=='1.5b' else 'reader-years-7b.jsonl'); done={(r['id'],r['condition']) for r in read_lines(path)}
    with path.open('a',encoding='utf-8') as f:
        for number,(qid,q,old,new,conditions) in enumerate(cases):
            for name in sorted(conditions,key=lambda k:H(qid+'|'+k)):
                if (qid,name) in done: continue
                result=server.call(conditions[name],q); prediction=norm(result['prediction']);
                append(f,{'id':qid,'condition':name,**result,'correct':int(prediction==(new if name=='target' else old)),
                          'said_old':int(prediction==old),'said_new':int(prediction==new)})
            if number%12==0: print('year study',number+1,flush=True)


def nested_reader(server):
    suffix='' if server.scale=='1.5b' else '-7b'; path=RESULT/f'reader-nested{suffix}.jsonl'; done={r['id'] for r in read_lines(path)}
    with path.open('a',encoding='utf-8') as f:
        for source,offset,n in [('music',0,96),('audit',240,240)]:
            cases,_=music(offset=offset); packs={r['id']:r for r in read_lines(RESULT/f'{source}-packing.jsonl')}
            for c in cases[:n]:
                if c.id in done: continue
                notes=''.join(c.docs[i].display for i in packs[c.id]['packets']['nested_medium']); result=server.call(notes,c.question)
                append(f,{'id':c.id,'sample':source,'condition':'nested_medium',**result,**score(result['prediction'],c.answers)})
            print('nested',server.scale,source,flush=True)


def memory_reader(server):
    from corpus import longmem
    cases,_=longmem(); selected=[c for c in cases if c.split=='test' and len(c.answers[0].split())<=4]; assert len(selected)==189
    packets={r['id']:r for r in read_lines(RESULT/'mem-packing.jsonl')}; suff='' if server.scale=='1.5b' else '-7b'
    path=RESULT/f'reader-mem{suff}.jsonl'; done={(r['id'],r['condition']) for r in read_lines(path)}
    with path.open('a',encoding='utf-8') as f:
        for j,c in enumerate(selected):
            r=packets[c.id]; modes={'medium':r['packets']['medium'],'nested_medium':r['packets']['nested_medium'],'gold':r['gold']}
            for mode in sorted(modes,key=lambda k:H('mem|'+c.id+'|'+k)):
                if (c.id,mode) in done: continue
                notes=''.join(c.docs[i].display for i in modes[mode]); response=server.call(notes,c.query)
                append(f,{'id':c.id,'family':c.group,'condition':mode,'numeric':bool(re.fullmatch(r'\s*\d+\s*',c.answers[0])),
                         'complete_sources':r['complete'].get(mode,1),**response,**score(response['prediction'],c.answers)})
            if j%50==0: print('memory answers',server.scale,j+1,flush=True)


def cache_study(server):
    all_cases,_=music(); packets={r['id']:r for r in read_lines(RESULT/'music.jsonl')}; enc=tokenizer(); selected=[]
    for c in all_cases:
        notes=''.join(d.display for d in c.docs); n=len(enc.encode_ordinary(notes))
        if 1200<=n<=5000: selected.append((c,notes,n))
        if len(selected)==12: break
    path=RESULT/'reader-cache.jsonl'; done={(r['id'],r['condition'],r['rep']) for r in read_lines(path)}
    with path.open('a',encoding='utf-8') as f:
        base=('full_fresh','full_warm','small_fresh')
        for rep in range(2):
            for j,(c,full,n) in enumerate(selected):
                short=''.join(c.docs[i].display for i in packets[c.id]['packets']['small']); shift=(j+rep)%3
                for cond in base[shift:]+base[:shift]:
                    if (c.id,cond,rep) in done: continue
                    prime=None
                    if cond=='full_warm': prime=server.call(full,'How many sections did the notes contain?',False,cap=1)
                    target=server.call(short if cond=='small_fresh' else full,c.question,cond=='full_warm')
                    append(f,{'id':c.id,'condition':cond,'rep':rep,'qwen4_archive_tokens':n,'prime':prime,**target,**score(target['prediction'],c.answers)})
            print('cache block',rep+1,flush=True)


def growth_cache(server):
    from corpus import longmem
    all_cases,_=longmem(); selected=sorted((c for c in all_cases if c.split=='test'),key=lambda c:H('growth-cache|'+c.id))[:48]
    packs={r['id']:r for r in read_lines(RESULT/'mem-packing.jsonl')}; path=RESULT/'growth-cache.jsonl'; done={(r['id'],r['condition']) for r in read_lines(path)}
    modes=('medium_fresh','nested_warm','medium_warm','nested_fresh')
    with path.open('a',encoding='utf-8') as f:
        for j,c in enumerate(selected):
            r=packs[c.id]; texts={k:''.join(c.docs[i].display for i in r['packets'][k]) for k in ('small','medium','nested_medium')}
            assert texts['nested_medium'].startswith(texts['small'])
            shift=j%4
            for mode in modes[shift:]+modes[:shift]:
                if (c.id,mode) in done: continue
                warm=mode.endswith('_warm'); k='nested_medium' if mode.startswith('nested') else 'medium'; prime=None
                if warm: prime=server.call(texts['small'],'Which speakers appear in the notes?',False,1)
                result=server.call(texts[k],c.query,warm,1); append(f,{'id':c.id,'condition':mode,'qwen4_tokens':r['tokens'][k],
                    'same_medium_text':texts['medium']==texts['nested_medium'],'complete_sources':r['complete'][k],'prime':prime,**result})
        print('growth timing cases',len(selected),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('tasks',nargs='+',choices=('qa','audit','edit','cache','growth','smoke','nested','memory')); p.add_argument('--scale',choices=['1.5b','7b'],default='1.5b'); a=p.parse_args()
    if any(k in a.tasks for k in ('cache','growth')) and a.scale!='1.5b': p.error('The cache protocols use the 1.5B reader.')
    with Server(a.scale) as s:
        for task in a.tasks:
            if task=='smoke': print(s.call('The archive answer is cobalt.','What is the archive answer?'),flush=True)
            else: {'qa':qa,'audit':lambda engine:qa(engine,True),'edit':edits,'cache':cache_study,'growth':growth_cache,'nested':nested_reader,'memory':memory_reader}[task](s)
