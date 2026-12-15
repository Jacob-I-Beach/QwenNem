from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import hashlib
import os
import shutil
import sys
import threading
import time
import requests

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "outputs" / "Qwen4-local" / "models"
SCRATCH = Path(__file__).resolve().parent
REV = "adc42b50ad912f36717a5c8836bd1922a18caac7"
BASE = f"https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF/resolve/{REV}/UD-IQ4_XS"
FILES = [
    ("Qwen4-35B-A3B-abliterated-UD-IQ4_XS-00001-of-00002.gguf", 20516282464, "7cfc30e5159a67346061c2084cf4e65f068b2b0ad17c12f255903767acdf317f"),
    ("Qwen4-35B-A3B-abliterated-UD-IQ4_XS-00002-of-00002.gguf", 11520258240, "419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4"),
]
CHUNK = 32 * 1024**2
local = threading.local()

def fetch(task):
    name, length, start, end = task
    if not hasattr(local, "session"):
        local.session = requests.Session()
    for attempt in range(6):
        try:
            url = f"{BASE}/{name}?download=true&chunk={start}"
            headers = {"Range": f"bytes={start}-{end}", "Accept-Encoding": "identity"}
            with local.session.get(url, headers=headers, stream=True, timeout=(12, 55)) as response:
                response.raise_for_status()
                expected_range = f"bytes {start}-{end}/{length}"
                if response.status_code != 206 or response.headers.get("Content-Range") != expected_range:
                    raise RuntimeError(f"unexpected range response {response.status_code}, {response.headers.get('Content-Range')}")
                wrote = 0
                with (DEST / (name + ".part")).open("r+b", buffering=0) as f:
                    f.seek(start)
                    for data in response.iter_content(1024**2):
                        if wrote + len(data) > end - start + 1:
                            raise RuntimeError("oversize range")
                        f.write(data)
                        wrote += len(data)
                if wrote != end - start + 1:
                    raise RuntimeError(f"short range: {wrote}")
                return task
        except (OSError, requests.RequestException, RuntimeError) as exc:
            if attempt == 5:
                raise RuntimeError(f"range {start} for {name} failed: {exc}") from exc
            time.sleep(min(1 + 2**attempt, 15))

def main():
    DEST.mkdir(parents=True, exist_ok=True)
    size_needed = sum(length for name,length,_ in FILES if not (DEST/name).exists() and not (DEST/(name+".part")).exists())
    if size_needed > shutil.disk_usage(DEST).free:
        sys.exit("Insufficient space for the selected model files")
    task_groups = []
    done = 0
    total = sum(length for _,length,_ in FILES)
    for name,length,_ in FILES:
        if (DEST/name).exists():
            done += length
            continue
        part = DEST/(name+".part")
        journal = SCRATCH/(name+".chunks")
        if part.exists() and part.stat().st_size != length:
            raise ValueError(f"Unexpected partial-file length for {name}")
        if not part.exists():
            journal.write_text("")
            with part.open("xb") as f:
                f.truncate(length)
        recorded = set(int(x) for x in journal.read_text().splitlines() if x.isdigit()) if journal.exists() else set()
        group=[]
        for start in range(0,length,CHUNK):
            end = min(length-1,start+CHUNK-1)
            if start in recorded: done+=end-start+1
            else: group.append((name,length,start,end))
        task_groups.append(group)
    tasks=[]
    for i in range(max(map(len,task_groups),default=0)):
        tasks.extend(g[i] for g in task_groups if i < len(g))
    print(f"Starting with {done/2**30:.2f} of {total/2**30:.2f} GiB verified-length ranges",flush=True)
    start_time=time.monotonic(); initial=done; previous=0
    with ThreadPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(fetch, task) for task in tasks]):
            name,_,start,end = fut.result()
            with (SCRATCH/(name+".chunks")).open("a") as f:
                f.write(f"{start}\n")
            done+=end-start+1
            now=time.monotonic()
            if now-previous >= 25 or done==total:
                print(f"{done/2**30:.2f}/{total/2**30:.2f} GiB, {(done-initial)/(now-start_time)/2**20:.1f} MiB/s",flush=True)
                previous=now
    for name,length,sha in FILES:
        final=DEST/name
        source=final if final.exists() else DEST/(name+".part")
        with source.open("rb") as f:
            actual=hashlib.file_digest(f,"sha256").hexdigest()
        if source.stat().st_size!=length or actual!=sha:
            raise ValueError(f"Checksum mismatch: {name} {actual}")
        if source!=final:
            os.rename(source,final)
        print(f"Verified {name} {sha}",flush=True)

if __name__=="__main__":
    main()
