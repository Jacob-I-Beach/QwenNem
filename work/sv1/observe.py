"""Metadata for all scheduled trials. No prompt text or personal histories are emitted."""
from pathlib import Path
import json,time,datetime,os,urllib.request
import psutil
root=Path(__file__).resolve().parent
def state():
    print(datetime.datetime.now().isoformat(timespec="seconds"))
    for x in sorted((root/'receipts').glob('s??.json')):
        r=json.loads(x.read_text(encoding='utf8'))
        print(x.stem,r['wall_s'],r['native_state'],str(sum('engine' in c for c in r['calls']))+'/'+str(len(r['calls'])),'generated',sum(c['usage'].get('completion_tokens',0) for c in r['calls']),[e["name"].split("__")[-1] for e in r['trace'] if e['event']=='call'])
    for f in root.glob('run-*/profile/projects/*/chats/*.jsonl'):
        try:
            print('active',round(time.time()-f.stat().st_ctime))
            for l in f.read_text(encoding='utf8').splitlines():
                r=json.loads(l)
                if r['type']=='assistant':
                    print('assistant',[p['functionCall']['name'] for p in r['message']['parts'] if 'functionCall' in p], r.get('usageMetadata',{}).get('candidatesTokenCount'))
        except (FileNotFoundError,ValueError):pass
    print("Free disk & available RAM (GiB)",round(psutil.disk_usage('C:/').free/2**30,2),round(psutil.virtual_memory().available/2**30,2))
    try:
        a=json.load(urllib.request.urlopen('http://127.0.0.1:8097/api/stats',timeout=2))
        print({k:a[k] for k in ('device','backend','ctx','busy','live_tokens','requests')})
    except OSError:print('offline')
if __name__=='__main__':state()
