"""Read only numeric counters during test-engine windows. No user message or other app contents."""
import urllib.request, json, time
from pathlib import Path
p=Path(__file__).resolve().parent
start=time.time()
while time.time()-start<2600:
    if (p/'receipts/s10.json').exists():break
    if list(p.glob('run-*/profile/projects/*/chats/*.jsonl')):
        try:
            a=json.load(urllib.request.urlopen('http://127.0.0.1:8097/api/stats',timeout=1))
            with (p/'samples.jsonl').open('a',encoding='utf-8') as out:
                out.write(json.dumps(dict(at=time.time(),**{k:a[k] for k in ('live_tokens','busy','device','ctx','requests')}))+'\n')
        except OSError:pass
    time.sleep(2)
