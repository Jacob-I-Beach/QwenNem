"""Render locked natural-history prompts for a Qwen4 laptop test. No inference calls or rentals."""
import argparse
import json
from pathlib import Path

from corpus import RESULT,H,longmem,tokenizer,dump
from analyze import read


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('out',type=Path); p.add_argument('--count',type=int,default=12); p.add_argument('--window',type=int,default=131072); a=p.parse_args()
    if a.count<1 or a.window<4096: p.error('Choose a positive count and a context of at least 4096.')
    a.out.mkdir(parents=True,exist_ok=False); data,_=longmem(); packs={r['id']:r for r in read(RESULT/'mem-packing.jsonl')}; limited={r['id']:r for r in json.loads((RESULT/'length-cases.json').read_text())}; enc=tokenizer()
    header='Read the conversation history. Use the supplied history as evidence. If the answer cannot be determined, answer unknown. Give a concise answer.\n\n'
    manifest=[]
    for c in sorted((c for c in data if c.split=='test'),key=lambda c:H('qwen4-native|'+c.id)):
        native=''.join(d.display for d in c.docs); end='\nQuestion: '+c.query
        length=len(enc.encode_ordinary(header+native+end))
        if length+2048>a.window: continue
        folder=a.out/H('case|'+c.id)[:16]; folder.mkdir()
        for mode in ('native','small','medium','nested_medium','length_limit','large'):
            selected=limited[c.id]['length_limit_units'] if mode=='length_limit' else packs[c.id]['packets'].get(mode,[])
            content=native if mode=='native' else ''.join(c.docs[i].display for i in selected)
            prompt=header+content+end
            (folder/(mode+'.txt')).write_text(prompt,encoding='utf-8')
            manifest.append({'id':c.id,'directory':folder.name,'mode':mode,'user_text_tokens':len(enc.encode_ordinary(prompt)),'sha256':H(prompt)})
        # Same archive prefix, different final question. Use this only for the warm-condition prime.
        small=''.join(c.docs[i].display for i in packs[c.id]['packets']['small'])
        for prefix,text in [('full',native),('small',small)]: (folder/f'warm-{prefix}.txt').write_text(header+text+'\nQuestion: Which speakers appear in this archive?',encoding='utf-8')
        if len(manifest)//6==a.count: break
    dump(a.out/'manifest.json',manifest)
    print(len(manifest)//6,'cases rendered. Score answers from the official release or blinded human review. Record server-reported input counts and actual cache hits.')


if __name__=='__main__': main()
