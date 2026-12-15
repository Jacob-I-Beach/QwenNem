"""Recovery for a cold ledger replay exceeding the shorter fixture transport timeout.
Keep the original lab directory untouched. Change only the HTTP wait on this replay."""
from paths14 import *
import lab14 as lab,follow14 as f,contextlib,subprocess
def repeat():
    root=lab.D/'follow'
    assert (root/'restored.json').exists()and not (OUT/'follow-replies.json').exists()
    folder=root/'check'
    hist=[json.loads(line)for line in (folder/'usage.json').read_bytes().splitlines()if line.strip()]
    prompt=[r['prompt_tokens']for r in hist]
    for row in hist:assert row['prompt_tokens']==39 or row['prompt_tokens']>=131072
    save(OUT/'transport.json',dict(abandoned_start=read(root/'before.json'),restored=read(root/'restored.json'),logged_requests=prompt,prior_timeout=150,retry_timeout=480,
        reason='The synchronous HTTP client inherited a 150-second read timeout from the short-task study. The first long request timed out without a returned answer. No comparison outcomes were recorded in that start. Retain the startup separately, repeat with only the transport timeout extended. Exclude its primer from the scored records.',
        script=sha(H/'retry14.py')))
    assert f.plan()==sha(OUT/'follow-plan.json')
    mode=read(OUT/'follow-plan.json')['policy'];res={}
    with lab.stock.reserve('follow-retry')as root:
        with lab.server(root/'check',mode)as z:
            lab.t.primer(z)
            call=z['call']
            def patient(path,body=None,timeout=10):
                return call(path,body,timeout=480 if path=='/v1/chat/completions' else timeout)
            z['call']=patient
            for name in f.ORDER:
                res[name]=f.replay(z,name);save(root/'progress.json',res)
    save(OUT/'follow-replies.json',res)
    save(OUT/'follow.json',lab.collect('follow-retry'))
if __name__=='__main__':
    repeat()
    subprocess.run([sys.executable,'-B','-X','utf8',str(H/'joint14.py'),'--live'],cwd=ROOT,check=True)
