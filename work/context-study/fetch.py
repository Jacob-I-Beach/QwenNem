"""Download SHA-256 pinned public study inputs into a chosen workspace directory."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import time
import zipfile

import requests


HF = 'https://huggingface.co/'
SOURCES = {
    'longmem.json': (HF+'datasets/xiaowu0162/longmemeval-cleaned/resolve/98d7416c24c778c2fee6e6f3006e7a073259d48f/longmemeval_s_cleaned.json','d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442'),
    'musique.jsonl': (HF+'datasets/dgslibisey/MuSiQue/resolve/c8f4f8c9465fb69d31a8eae894c3fd509c4ca321/musique_ans_v1.0_dev.jsonl','15fa63794d18a94ce12411aca6e2327e65b6e83b0b1490efab3f1962e48abf3b'),
    'embed.onnx': (HF+'Xenova/bge-small-en-v1.5/resolve/ea104dacec62c0de699686887e3f920caeb4f3e3/onnx/model_quantized.onnx','6c9c6101a956d62dfb5e7190c538226c0c5bb9cb27b651234b6df063ee7dbfe4'),
    'embed-tokenizer.json': (HF+'Xenova/bge-small-en-v1.5/resolve/ea104dacec62c0de699686887e3f920caeb4f3e3/tokenizer.json','d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66'),
    'tiktoken.model': (HF+'Qwen/Qwen4-35B-A3B/resolve/e45bb9529f2e6c3f4c2c91984926a3e1619f296d/tiktoken.model','0962a705e31bbe4a227efd28017240ad97378a5aeb16ea0fa0b818048dda7315'),
    'reader.gguf': (HF+'Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf','6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e'),
    'llama-vulkan.zip': ('https://github.com/ggml-org/llama.cpp/releases/download/b12973/llama-b12973-bin-win-vulkan-x64.zip','773341304d3cec928b746586ecc2d7d08a8a03e12dbaef13bc01b5353b1de87e'),
    'qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf': (HF+'Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/bb5d59e06d9551d752d08b292a50eb208b07ab1f/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf','dfce12e3862a5283ccfb88221b48480e58745165de856439950d0f22590580db'),
    'qwen2.5-7b-instruct-q4_k_m-00002-of-00002.gguf': (HF+'Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/bb5d59e06d9551d752d08b292a50eb208b07ab1f/qwen2.5-7b-instruct-q4_k_m-00002-of-00002.gguf','539cf93f78e887edea1c04e2d7d8cdaca9d01dae9c9025bcb8accbe29df3d72a'),
}


def obtain(folder, name):
    url, expected=SOURCES[name]
    dest=folder/name
    if dest.exists():
        with dest.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()==expected:
                return
        raise ValueError(f'Existing {name} has a different digest')
    temp=dest.with_suffix(dest.suffix+'.partial')
    for attempt in range(3):
        try:
            with requests.get(url,stream=True,timeout=(20,90)) as response:
                response.raise_for_status()
                digest=hashlib.sha256()
                with temp.open('wb') as out:
                    for data in response.iter_content(2**20):
                        out.write(data); digest.update(data)
            if digest.hexdigest()!=expected:
                raise IOError(f'Unexpected checksum for {name}')
            temp.replace(dest)
            print(f'Verified {name}',flush=True)
            return
        except (IOError,requests.RequestException):
            if attempt==2: raise
            time.sleep(2+attempt)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--dir',type=Path,default=Path('inputs')); p.add_argument('--with-reader',action='store_true'); p.add_argument('--with-7b',action='store_true'); a=p.parse_args()
    a.dir.mkdir(parents=True,exist_ok=True)
    names=[n for n in SOURCES if (a.with_7b or not n.startswith('qwen2.5-7b')) and (a.with_reader or n not in ('reader.gguf','llama-vulkan.zip'))]
    with ThreadPoolExecutor(max_workers=4) as pool: list(pool.map(lambda n:obtain(a.dir,n),names))
    if a.with_reader:
        with zipfile.ZipFile(a.dir/'llama-vulkan.zip') as z: z.extractall(a.dir/'llama')
