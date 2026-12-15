"""Embed all accessible units, including distractors, without reading support labels."""
import argparse
from pathlib import Path
import sys
import time

from corpus import CACHE, INPUT, ROOT, H, dataset, dump
if (ROOT/'deps').is_dir(): sys.path.insert(0,str(ROOT/'deps'))
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

QUERY_PREFIX='Represent this sentence for searching relevant passages: '


def encode_dataset(name,threads=4):
    cases,_=dataset(name)
    by_text={}
    for c in cases:
        by_text[QUERY_PREFIX+c.question]=None
        for d in c.docs: by_text[d.semantic]=None
    texts=list(by_text); del cases,by_text
    CACHE.mkdir(exist_ok=True)
    tok=Tokenizer.from_file(str(INPUT/'embed-tokenizer.json')); tok.enable_truncation(max_length=128); tok.no_padding()
    options=ort.SessionOptions(); options.intra_op_num_threads=threads; options.inter_op_num_threads=1
    sess=ort.InferenceSession(str(INPUT/'embed.onnx'),options,providers=['CPUExecutionProvider'])
    # Explicit right padding within length buckets; quantized BGE runs on the CPU.
    order=sorted(range(len(texts)),key=lambda i:len(texts[i]))
    mmap=np.lib.format.open_memmap(CACHE/f'{name}-vectors.partial.npy',mode='w+',dtype=np.float32,shape=(len(texts),384))
    start=time.perf_counter()
    for pos in range(0,len(order),32):
        batch=order[pos:pos+32]
        encoded=tok.encode_batch([texts[i] for i in batch]); width=max(len(e.ids) for e in encoded)
        ids=np.zeros((len(batch),width),dtype=np.int64); mask=np.zeros_like(ids)
        for j,e in enumerate(encoded): ids[j,:len(e.ids)]=e.ids; mask[j,:len(e.ids)]=1
        vectors=sess.run(None,{'input_ids':ids,'attention_mask':mask,'token_type_ids':np.zeros_like(ids)})[0][:,0,:].copy()
        vectors/=np.maximum(np.linalg.norm(vectors,axis=1,keepdims=True),1e-12)
        mmap[batch]=vectors
        if pos%16384==0: print(f'{name} {pos}/{len(texts)} {time.perf_counter()-start:.1f}s',flush=True)
    mmap.flush(); del mmap
    (CACHE/f'{name}-vectors.partial.npy').replace(CACHE/f'{name}-vectors.npy')
    dump(CACHE/f'{name}-index.json',{H(t):i for i,t in enumerate(texts)})
    print(f'{name} encoded {len(texts)} unique inputs in {time.perf_counter()-start:.1f}s',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('dataset',choices=['mem','music','audit']); p.add_argument('--threads',type=int,default=4); a=p.parse_args(); encode_dataset(a.dataset,a.threads)
