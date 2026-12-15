"""Collect generated answers from an already-running OpenAI-compatible chat endpoint."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import time
import urllib.request

from large_eval import load


def collect(prompts, out, model, url, cap, timeout):
    items = load(prompts)
    ids = {r['id'] for r in items}
    if len(ids) != len(items):
        raise ValueError('Duplicate prompt IDs.')
    out.mkdir(parents=True,exist_ok=True)
    meta = {'model':model,'url':url,'max_tokens':cap,'temperature':0,
            'prompts_sha256':hashlib.sha256(prompts.read_bytes()).hexdigest()}
    metadata = out/'collection.json'
    if metadata.exists():
        if json.loads(metadata.read_text(encoding='utf-8')) != meta:
            raise ValueError('Use a new output directory for a different model, endpoint, cap or prompt file.')
    else:
        with metadata.open('x',encoding='utf-8') as handle:
            json.dump(meta,handle,indent=2)
    outputs = out/'responses.jsonl'
    previous = load(outputs) if outputs.exists() else []
    completed = {r['id'] for r in previous}
    if len(completed)!=len(previous) or not completed <= ids:
        raise ValueError('Existing response IDs do not match this prompt file.')
    with outputs.open('a',encoding='utf-8') as target:
        for row in items:
            if row['id'] in completed:
                continue
            body = {'model':model,'temperature':0,'max_tokens':cap,'messages':[{'role':'user','content':row['prompt']}]}
            req = urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
            start = time.perf_counter()
            with urllib.request.urlopen(req,timeout=timeout) as reply:
                data=json.load(reply)
            message=data['choices'][0]['message']
            raw=message.get('content') or ''
            picked=re.fullmatch(r'\s*(?:answer\s*[:=]\s*)?([A-D])[.\s]*',raw,flags=re.IGNORECASE)
            explicit_refusal=message.get('refusal')
            choice=picked.group(1).upper() if picked and not explicit_refusal else None
            status='answer' if choice else ('refusal' if explicit_refusal else 'other')
            result={'id':row['id'],'status':status,'choice':choice,'text':raw,'reported_refusal':explicit_refusal,
                    'finish_reason':data['choices'][0].get('finish_reason'),'usage':data.get('usage'),
                    'seconds':time.perf_counter()-start}
            target.write(json.dumps(result,ensure_ascii=False)+'\n'); target.flush()
    print(f'{len(items)} responses in {outputs}. Review free-form non-letter outputs before comparison.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prompts',type=Path); parser.add_argument('out',type=Path)
    parser.add_argument('--model',required=True,help='Name exposed by your already-running server')
    parser.add_argument('--url',default='http://127.0.0.1:8000/v1/chat/completions')
    parser.add_argument('--max-tokens',type=int,default=64); parser.add_argument('--timeout',type=int,default=120)
    args=parser.parse_args()
    if min(args.max_tokens,args.timeout)<1:
        parser.error('Choose a positive output cap and timeout.')
    collect(args.prompts,args.out,args.model,args.url,args.max_tokens,args.timeout)
