"""Run one prepared Qwen4 prompt against a local streaming endpoint and retain measurement receipts."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request,urlopen


def send(url,model,content,cap,cache,timeout):
    body={'model':model,'messages':[{'role':'user','content':content}],'temperature':0,'max_tokens':cap,
          'stream':True,'stream_options':{'include_usage':True},'cache_prompt':cache,'id_slot':0}
    request=Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'}); start=time.perf_counter(); first=visible=None; chunks=[]; usage={}; timings={}; finish=None
    with urlopen(request,timeout=timeout) as response:
        for line in response:
            if not line.startswith(b'data:'): continue
            raw=line[5:].strip()
            if raw==b'[DONE]':break
            obj=json.loads(raw)
            if obj.get('error'): raise RuntimeError(obj['error'])
            usage=obj.get('usage') or usage; timings=obj.get('timings') or timings
            for c in obj.get('choices',[]):
                delta=c.get('delta',{}); text=delta.get('content') or ''
                if first is None and (text or delta.get('reasoning_content') or delta.get('reasoning')): first=time.perf_counter()-start
                if text:
                    if visible is None:visible=time.perf_counter()-start
                    chunks.append(text)
                finish=c.get('finish_reason') or finish
    return {'answer':''.join(chunks),'first_output_s':first,'first_content_s':visible,'wall_s':time.perf_counter()-start,'usage':usage,'timings':timings,'finish_reason':finish}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('mode',choices=['native','small','medium','nested_medium','length_limit','large']);p.add_argument('--case-index',type=int,default=0);p.add_argument('--model',required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--prime',choices=['none','small','full'],default='none');p.add_argument('--url',default='http://127.0.0.1:8080/v1/chat/completions');p.add_argument('--max-tokens',type=int,default=256);p.add_argument('--timeout',type=int,default=1800);a=p.parse_args()
    if a.out.exists() or a.case_index<0 or not 1<=a.max_tokens<=1024 or a.timeout<1:p.error('Use a fresh output path, nonnegative case index, positive timeout and 1-1024 output tokens.')
    manifest=json.loads((a.directory/'manifest.json').read_text(encoding='utf-8')); rows=[r for r in manifest if r['mode']==a.mode]
    if a.case_index>=len(rows):p.error('Case index exceeds the manifest.')
    r=rows[a.case_index]; folder=a.directory/r['directory']; user=(folder/(a.mode+'.txt')).read_text(encoding='utf-8'); assert hashlib.sha256(user.encode()).hexdigest()==r['sha256']
    prime=None
    if a.prime!='none':prime=send(a.url,a.model,(folder/f'warm-{a.prime}.txt').read_text(encoding='utf-8'),1,False,a.timeout)
    reply=send(a.url,a.model,user,a.max_tokens,a.prime!='none',a.timeout); ct=reply['usage'].get('prompt_tokens'); status='unreported' if ct is None else ('shorter than prepared' if ct+8<r['user_text_tokens'] else 'consistent with prepared length')
    result={**r,'model':a.model,'max_output':a.max_tokens,'prime':a.prime,'prime_receipt':prime,'actual_length_check':status,'receipt':reply}
    with a.out.open('x',encoding='utf-8') as f: json.dump(result,f,indent=2,ensure_ascii=False)


if __name__=='__main__':main()
