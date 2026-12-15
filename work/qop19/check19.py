"""Local identity, coverage, restoration and integrity receipts. Does not read a chat, project file or personal profile content beyond its expected guide and structured config."""
from paths19 import *
import server19 as s
sys.path.insert(0,str(H.parent/'qop15'))
import identity15
def host():
    before=read(PRIOR/'verification-host.json')
    active=identity15.snapshot()
    assert active==before['settings']
    expected=before['checkpoint']
    for n,d in expected['shards'].items():
        f=APP/'models'/n
        assert sha(f)==d['sha256'] and f.stat().st_size==d['bytes']
        print('Original shard verified',n,flush=True)
    res=O/'Qwen4-supervision/future-replication.zip'
    assert sha(res)==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
    tasks={name:{q:read(H/n/(q+'.json'))for q in ('before','restored')}for name,n in {'main':'runs/agent','capture':'capture/train','generation':'runs/transfer','application':'runs/application','traincheck':'capture/fitcheck'}.items()}
    assert all(not x['restored']['state']['unloaded']and not x['restored']['state']['loading']for x in tasks.values())
    owned=[p for p in s.psutil.process_iter(['name','exe']) if p.info['exe'] and Path(p.info['exe']) in (H/'paired.exe',LAST/'study.exe',H.parent/'qop16/reader.exe')]
    assert not owned and identity15.snapshot()==active
    status=s.status()
    save(OUT/'host.json',dict(at=now(),runtime=active,checkpoint=expected,locked_archive_digest_verified=True,remaining_workers=len(owned),restorations=tasks,service=status))
    print(status)
def checks():
    import lessons19 as l,oracle19 as oracle,analysis19 as a,outcomes19 as u
    assert digest(enc(l.testbank()))==read(OUT/'weights-plan.json')['transfer_inputs']
    assert oracle.audit(sum(l.bank().values(),[]))==read(OUT/'oracle.json')
    assert a.analyze()==read(OUT/'daily-results.json')and u.analyze()==read(OUT/'weight-results.json')
    assert (OUT/'weight-trials.csv').read_bytes()==u.csv_data()
    assert all(sha(H/k)==v for k,v in read(OUT/'daily-plan.json')['source'].items())
    assert all(sha(H/k)==v for k,v in read(OUT/'application-plan.json')['drivers'].items())
    checks=[('learn19.py','fit-plan','impl'),('lessons19.py','weights-plan','dataset'),('release19.py','release-plan','controller')]
    for name,plan,k in checks:assert sha(H/name)==read(OUT/(plan+'.json'))[k]
    assert sha(OUT/'paired.patch')==read(OUT/'paired-build.json')['patch']and sha(H/'paired.exe')==read(OUT/'paired-build.json')['digest']
    print('Live files and offline scoring agree.')
if __name__=='__main__':checks();host()
