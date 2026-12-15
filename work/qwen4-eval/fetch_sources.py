"""Restore the public items and archived answers used by this experiment."""
from pathlib import Path
import argparse
import hashlib
import io
import zipfile
import requests

HERE=Path(__file__).resolve().parent
DATA=HERE/"data"
SOURCES=[
    ("livebench/model_answer","bc43a286b08243d6dcfa89ba2e906283e9adac9c","data/leaderboard-00000-of-00001.parquet","live-answer"),
    ("livebench/model_judgment","9704e5da7bfbefe75ac1482a13de827127295993","data/leaderboard-00000-of-00001.parquet","live-grades"),
    ("livebench/model_judgment","5896e3b11081702c7f93f4733605fa4f5a072a11","data/leaderboard-00000-of-00001.parquet","archive-grades-5896e3b1"),
    ("livebench/coding","a958549fdd8aa57be0a3fafe7b205ffc160ed5f4","data/test-00000-of-00001.parquet","live-coding"),
    ("livebench/reasoning","6fc6498a5dfba553f69f4413feabade1f1a2d384","data/test-00000-of-00001.parquet","live-reason"),
    ("mlfoundations-dev/gpt-4.1-2025-04-14_eval_68b3","61ff87554d3ddab383a2743f7c4e82cc1c5b4411","AIME25-train-00000-of-00001.parquet","gpt41-aime"),
    ("mlfoundations-dev/gpt-4o_eval_5ed6","5fed180a525c77ce0d87a8be07f7f863cc53499a","AIME25-train-00000-of-00001.parquet","gpt4o-aime"),
    ("openai/graphwalks","6fe75ac25ccf55853294fe7995332d4f59d91bfb","graphwalks_128k_and_shorter.parquet","graphwalks-2025"),
]

def main():
    DATA.mkdir(exist_ok=True)
    for repo,revision,rel,name in SOURCES:
        output=DATA/(name+".parquet")
        if output.exists():continue
        url=f"https://huggingface.co/datasets/{repo}/resolve/{revision}/{rel}"
        with requests.get(url,stream=True,timeout=(10,90)) as r:
            r.raise_for_status();part=output.with_suffix(".part")
            with part.open("wb") as f:
                for chunk in r.iter_content(1<<20):f.write(chunk)
            part.replace(output)
        print(output.name,flush=True)
    if not (HERE/"wasi/python.wasm").exists():
        src="https://github.com/brettcannon/cpython-wasi-build/releases/download/v3.14.0/python-3.14.0-wasi_sdk-24.zip"
        r=requests.get(src,timeout=90);r.raise_for_status()
        if hashlib.sha256(r.content).hexdigest()!="54aa3e33ebb45e03b5c13b86ce8742b45bb94e394925622fa66c4700f6782979":raise ValueError("WASI checksum mismatch")
        root=(HERE/"wasi").resolve()
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            if any(not (root/f.filename).resolve().is_relative_to(root) for f in z.infolist()):raise ValueError("Invalid archive path")
            z.extractall(root)

if __name__=="__main__":main()
