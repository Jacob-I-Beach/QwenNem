"""Create a compact release with checked results and file digests; exclude source corpora and weights."""
import hashlib
import json
from pathlib import Path
import platform
from zipfile import ZipFile,ZIP_DEFLATED

from corpus import ROOT,RESULT,dump
from verify_study import basics


def main():
    basics()
    output=ROOT.parent.parent/'outputs'/'evidence-and-compute-kit.zip'
    papers=json.loads((ROOT/'literature.json').read_text(encoding='utf-8'))
    plans=sorted(p.name for p in ROOT.glob('*plan.txt'))+['protocol.txt']
    dump(RESULT/'environment.json',{'date_local':'2026-12-07','timezone':'America/New_York','python':platform.python_version(),'platform':platform.platform(),
         'cpu':'Intel Core i7-13700F','system_ram_gib_approx':32,'gpu':'NVIDIA GeForce RTX 4060','gpu_memory_mib_reported':8188,'nvidia_driver':'610.88',
         'llama_cpp':'b12973 / 59b716523 / Windows Vulkan','torch':'2.10.0+cpu','onnxruntime':'1.23.2 CPU','tiktoken':'0.12.0',
         'literature_entries':len(papers),'paid_gpu_usd':0,'scored_reader_generations':4782,'paired_intervention_records':3780,'from_scratch_runs':60,
         'local_protocol_sha256':{k:hashlib.sha256((ROOT/k).read_bytes()).hexdigest() for k in plans}})
    root_names=['README.txt','requirements.txt','search-notes.txt','literature.json','year-review.json']+plans+[p.name for p in sorted(ROOT.glob('*.py')) if p.name!='release.py']
    result_files=[p for p in sorted(RESULT.rglob('*')) if p.is_file() and p.suffix in ('.json','.jsonl','.png')]
    files=[ROOT/n for n in root_names]+result_files; names=[p.relative_to(ROOT).as_posix() for p in files]
    assert len(set(names))==len(files)
    hashes={n:hashlib.sha256(p.read_bytes()).hexdigest() for n,p in zip(names,files)}
    with ZipFile(output,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
        for n,p in zip(names,files):z.write(p,n)
        z.writestr('manifest-sha256.json',json.dumps(hashes,indent=2))
    with ZipFile(output) as z:
        assert z.testzip() is None
        assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in hashes.items())
        assert len(z.namelist())==len(hashes)+1 and len(json.loads(z.read('results/target-examples-manifest.json')))==72
    print(len(hashes),'files hash-verified;',output.stat().st_size,'bytes')


if __name__=='__main__': main()
