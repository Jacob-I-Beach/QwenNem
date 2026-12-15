"""Compare a native long context with a disk-backed source index on synthetic records."""

import argparse
import base64
from contextlib import closing
import hashlib
import json
from pathlib import Path
import random
import re
import sqlite3
import statistics
import time
import urllib.request


REV = 'e45bb9529f2e6c3f4c2c91984926a3e1619f296d'
VOCAB_URL = f'https://huggingface.co/Qwen/Qwen4-35B-A3B/resolve/{REV}/tiktoken.model'
VOCAB_HASH = '0962a705e31bbe4a227efd28017240ad97378a5aeb16ea0fa0b818048dda7315'
PATTERN = r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?[\p{L}\p{M}]+|\p{N}| ?[^\s\p{L}\p{M}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+"
LIMIT = 8
RESERVE = 2048
MODES = ('native','recent','keyword','search','linked','adaptive')
FAMILIES = ('direct','two-hop','revision','total')


def tokenizer(path):
    import tiktoken
    if not path.exists():
        with urllib.request.urlopen(VOCAB_URL,timeout=45) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != VOCAB_HASH:
            raise ValueError('Vocabulary failed its digest check.')
        path.write_bytes(data)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != VOCAB_HASH:
        raise ValueError('Choose the pinned Qwen4 vocabulary.')
    ranks = {base64.b64decode(token):int(rank) for token,rank in (line.split() for line in raw.splitlines() if line.strip())}
    enc = tiktoken.Encoding(name='qwen4-ordinary-text',pat_str=PATTERN,mergeable_ranks=ranks,special_tokens={})
    assert enc.encode_ordinary('Write a Python function') == [7734,264,12654,709]  # Official text encoding example.
    return enc


def doc_id(n):
    return f'D{n:06d}'


def filler(n,seed):
    rng = random.Random(seed + n*1103)
    item = rng.choice(('valves','crates','clips','lamp bases','brackets','blueprints'))
    site = rng.choice(('north shed','depot','east pier','storehouse','annex','workshop'))
    color = rng.choice(('silver','red','ochre','green','blue','ivory'))
    return (f'At the {site} the crew inspected {rng.randrange(5,89)} {item}. '
            f'The {color} bins stayed in service after the routine inventory inspection.')


def record(n,body):
    return f'{doc_id(n)} | {body}\n'


def code(rng):
    return ''.join(rng.choices('ABCDEFGHJKLMNPQRSTUVWXYZ',k=6))


def make_questions(rows,seed):
    rng = random.Random(seed)
    counts = (1,3,3,12)
    slots = iter(random.Random(seed+16993).sample(range(1,rows+1),8*sum(counts)))
    edits, questions = {}, []
    for family, count in zip(FAMILIES,counts):
        for trial in range(8):
            places = sorted(next(slots) for _ in range(count))
            ids = [doc_id(p) for p in places]
            tag, answer = 'case'+code(rng).lower(), code(rng)
            if family == 'direct':
                question = f'What dispatch code was issued to {tag}?'
                bodies = [f'The dispatch code issued to {tag} is {answer}.']
            elif family == 'two-hop':
                question = f'Which depot code applies to {tag}?'
                bodies = [f'The route for {tag} is recorded in [[{ids[1]}]].',
                          f'The receiving route uses the depot authorization in [[{ids[2]}]].',
                          f'The authorized depot code for this route is {answer}.']
            elif family == 'revision':
                question = f'What is the current seal for {tag} after all recorded amendments?'
                bodies = [f'{tag} originally used seal {code(rng)}. The amendment is filed in [[{ids[1]}]].',
                          f'The interim replacement seal was {code(rng)}. The final correction is filed in [[{ids[2]}]].',
                          f'This correction supersedes the interim seal. The effective seal is {answer}.']
            else:
                question = f'What is the sum of every contribution to ledger {tag}?'
                units = [rng.randrange(2,45) for _ in places]
                bodies = [f'The contribution to ledger {tag} is {v} units.' for v in units]
                answer = str(sum(units))
            edits.update(zip(places,bodies))
            questions.append({'case':f'{family}-{trial+1}','family':family,'question':question,'gold':answer,'sources':ids})
    return edits, questions


def retrieve(db,question):
    # Search and linked search share the same anchors and eight-record ceiling.
    terms = re.findall('[a-z0-9]+',question.lower())
    query = ' OR '.join('"'+t+'"' for t in dict.fromkeys(terms))
    sql = 'SELECT rowid FROM search WHERE search MATCH ? ORDER BY rank,rowid LIMIT ?'
    raw = [n for n, in db.execute(sql,(query,LIMIT))]
    slots = ','.join('?' for _ in terms)
    rare = db.execute(f'SELECT term FROM terms WHERE term IN ({slots}) ORDER BY doc,term LIMIT 1',terms).fetchone()
    anchors = [n for n, in db.execute(sql,('"'+rare[0]+'"',LIMIT))] if rare else []
    ranked = list(dict.fromkeys(anchors+raw))[:LIMIT]
    linked = []
    for start in ranked:
        queue = [start]
        while queue and len(linked)<LIMIT:
            n = queue.pop(0)
            if n in linked:
                continue
            linked.append(n)
            body, = db.execute('SELECT text FROM docs WHERE n=?',(n,)).fetchone()
            for n_str in re.findall(r'\[\[D(\d{6})\]\]',body):
                queue.append(int(n_str))
    recent = [n for n, in db.execute('SELECT n FROM docs ORDER BY n DESC LIMIT ?', (LIMIT,))]
    adaptive = linked
    if rare and re.search(r'\b(sum|total)\b',question.lower()):
        # A total needs the complete posting list. This route assumes an exact ledger tag.
        adaptive = [n for n, in db.execute('SELECT rowid FROM search WHERE search MATCH ? ORDER BY rowid', ('"'+rare[0]+'"',))]
    return {key:[doc_id(n) for n in sorted(values)] for key,values in [('recent',recent),('keyword',raw),('search',ranked),('linked',linked),('adaptive',adaptive)]}


def build(out, window, seed, vocab):
    if window < 32768:
        raise ValueError('Use at least 32768 tokens for this study.')
    enc = tokenizer(vocab)
    count = lambda t: len(enc.encode_ordinary(t))
    room = window-RESERVE
    estimate = statistics.mean(count(record(i,filler(i,seed))) for i in range(1,257))
    initial = int(.94*room/estimate)
    edits, questions = make_questions(initial,seed)
    records,used = [],0
    while True:
        n = len(records)+1
        line = record(n,edits.get(n) or filler(n,seed))
        size = count(line)
        if used+size > room:
            break
        used += size
        records.append(line)
    assert len(records)>=max(edits)
    corpus = ''.join(records)
    actual = count(corpus)
    assert room-120 <= actual <= room
    out.mkdir(parents=True,exist_ok=False)
    with closing(sqlite3.connect(out/'archive.sqlite')) as db, db:
        db.execute('CREATE TABLE docs (n INTEGER PRIMARY KEY,text TEXT NOT NULL)')
        db.execute("CREATE VIRTUAL TABLE search USING fts5(text,content='docs',content_rowid='n')")
        db.execute("CREATE VIRTUAL TABLE terms USING fts5vocab(search,'row')")
        db.executemany('INSERT INTO docs VALUES(?,?)',enumerate(records,1))
        db.execute("INSERT INTO search(search) VALUES('rebuild')")
        marks = {f:{m:[] for m in MODES} for f in FAMILIES}
        lengths = {m:[] for m in MODES}
        id_set = {doc_id(n) for n in range(1,len(records)+1)}
        for q in questions:
            q['selection'] = retrieve(db,q['question'])
            q['user_text_tokens'] = {}
            required = set(q['sources'])
            assert required <= id_set
            for mode in MODES:
                visible = id_set if mode=='native' else set(q['selection'][mode])
                marks[q['family']][mode].append(required <= visible)
                instruction = prompt(q,source(db,q,mode,corpus))
                size = count(instruction)
                q['user_text_tokens'][mode] = size
                lengths[mode].append(size)
    summary = {'window':window,'archive_text_tokens':actual,'records':len(records),'seed':seed,'tokenizer_revision':REV,
               'archive_sha256':hashlib.sha256(corpus.encode()).hexdigest(),'questions_per_family':8,'fixed_retrieval_record_limit':LIMIT,
               'cases_with_all_required_sources':{f:{m:sum(v) for m,v in group.items()} for f,group in marks.items()},
               'user_text_tokens_min_max':{m:[min(v),max(v)] for m,v in lengths.items()}}
    assert max(lengths['native'])+512 < window
    (out/'cases.json').write_text(json.dumps(questions,indent=2),encoding='utf-8')
    (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))


def source(db,q,mode,corpus=None):
    if mode == 'native':
        if corpus is not None:
            return corpus
        return ''.join(t for t, in db.execute('SELECT text FROM docs ORDER BY n'))
    return ''.join(db.execute('SELECT text FROM docs WHERE n=?',(int(k[1:]),)).fetchone()[0] for k in q['selection'][mode])


def prompt(q, context):
    return ('Read the archive excerpts. Bracketed document IDs point to other entries. '
            'Give a JSON object with answer (the code or number) and sources (all document IDs establishing it). '
            'If the excerpts give insufficient evidence, answer unknown.\n\n'
            + context + '\nQuestion: ' + q['question'])


def run(directory,mode,case):
    items = json.loads((directory/'cases.json').read_text(encoding='utf-8'))
    q = next((q for q in items if q['case']==case),None)
    if q is None:
        raise ValueError('Unknown case. Choose one of '+', '.join(q['case'] for q in items))
    with closing(sqlite3.connect((directory/'archive.sqlite').resolve().as_uri()+'?mode=ro',uri=True)) as db:
        return q, prompt(q,source(db,q,mode))


def ask(url,model,content,timeout):
    body={'model':model,'messages':[{'role':'user','content':content}],'temperature':0,'max_tokens':512,
          'stream':True,'stream_options':{'include_usage':True}}
    request=urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    started=time.perf_counter()
    first_output,first_answer,reason=None,None,None
    answer,usage,timings=[],{},{}
    with urllib.request.urlopen(request,timeout=timeout) as response:
        for line in response:
            if not line.startswith(b'data:'):
                continue
            chunk=line[5:].strip()
            if chunk==b'[DONE]':
                break
            item=json.loads(chunk)
            if item.get('error'):
                raise RuntimeError(item['error'])
            usage=item.get('usage') or usage
            timings=item.get('timings') or timings
            for choice in item.get('choices',[]):
                delta=choice.get('delta',{})
                visible=delta.get('content') or ''
                if first_output is None and (visible or delta.get('reasoning_content') or delta.get('reasoning')):
                    first_output=time.perf_counter()-started
                if visible:
                    if first_answer is None:
                        first_answer=time.perf_counter()-started
                    answer.append(visible)
                reason=choice.get('finish_reason') or reason
    return {'text':''.join(answer),'finish_reason':reason,'usage':usage,'server_timings':timings,
            'first_output_seconds':first_output,'first_content_seconds':first_answer,'elapsed_seconds':time.perf_counter()-started}


def grade(q,text):
    cleaned=text.strip()
    if cleaned.startswith('```') and cleaned.endswith('```'):
        cleaned=cleaned.split('\n',1)[-1][:-3].strip()
    try:
        result=json.loads(cleaned)
    except ValueError:
        return {'parsed':False}
    if not isinstance(result,dict) or not isinstance(result.get('sources'),list) or not all(isinstance(v,str) for v in result['sources']):
        return {'parsed':False}
    return {'parsed':True,'answer_exact':str(result.get('answer','')).strip().upper()==q['gold'],
            'source_set_exact':set(result['sources'])==set(q['sources'])}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='action',required=True)
    creation=commands.add_parser('build'); creation.add_argument('directory',type=Path)
    creation.add_argument('--window',type=int,default=131072); creation.add_argument('--seed',type=int,default=813)
    creation.add_argument('--vocab',type=Path,default=Path('tiktoken.model'))
    for command in ('prompt','ask'):
        p=commands.add_parser(command); p.add_argument('directory',type=Path); p.add_argument('mode',choices=MODES); p.add_argument('case'); p.add_argument('--out',type=Path,required=True)
        if command=='ask':
            p.add_argument('--model',required=True); p.add_argument('--url',default='http://127.0.0.1:8080/v1/chat/completions')
            p.add_argument('--timeout',type=int,default=1800)
    args=parser.parse_args()
    if args.action=='build':
        build(args.directory,args.window,args.seed,args.vocab); return
    q,content=run(args.directory,args.mode,args.case)
    if args.out.exists():
        parser.error('Choose a new output path.')
    if args.action=='prompt':
        with args.out.open('x',encoding='utf-8') as out:
            out.write(content)
        return
    reply=ask(args.url,args.model,content,args.timeout)
    expected_count=q['user_text_tokens'][args.mode]
    reported_count=reply['usage'].get('prompt_tokens')
    length_check='unreported' if reported_count is None else ('shorter than prepared' if reported_count+8<expected_count else 'consistent with prepared length')
    result={'case':q['case'],'mode':args.mode,'model':args.model,'expected_user_tokens':expected_count,'server_length_check':length_check,
            'reply':reply,'score':grade(q,reply['text']),'expected':q['gold'],'required_sources':q['sources']}
    with args.out.open('x',encoding='utf-8') as out:
        json.dump(result,out,ensure_ascii=False,indent=2)


if __name__=='__main__':
    main()
