"""The 60-second first-move comparison isolates the effect of overriding temperature."""
from fork import *
def sampling_lock():
    target=DEST/'sampling-protocol.json'
    spec={'reason':'All four original model trials missed the deadline. The session driver imposed zero temperature and a seed. Compare what Qwen does in the first 60 seconds when those overrides are removed.',
          'design':'Use initial requests s01-s04 exactly as saved. Extra High remains on. Restore the absence of temperature and seed in the incoming Desktop payload, confirmed in a scripted session before live trials. Compare first completed generation or action within 60 s with those same requests from the free runs (censor both at 60 s). No second action, no user intervention. The comparison is exploratory, not a completion grade or an estimate of ordinary latency. Dispatch running tools is outside the first move test. If this leads to useful first moves, use it in a follow-up full native comparison under the repaired rule.',
          'run_order':['s03','s01','s04','s02'],'script':sha(Path(__file__).read_bytes()),'driver':sha((HERE/'fork.py').read_bytes())}
    if target.exists():assert load(target)==spec
    else:save(target,spec)
    return spec
def verify_incoming():
    import run,threading
    class Probe(run.Gateway):
        def do_POST(self):
            req=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            sample={k:req.get(k,'omitted') for k in ('temperature','seed','model','reasoning_effort','max_tokens','top_p','stream')}
            print(sample,flush=True)
            save(HERE/'incoming.json',sample)
            self.respond(b'data: {"id":"fixture","model":"qwen4-local","choices":[{"index":0,"delta":{"role":"assistant","content":"OK"}}]}\n\ndata: {"id":"fixture","model":"qwen4-local","choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n','text/event-stream')
    with run.nt.QuietServer(('127.0.0.1',0),Probe) as g:
        g.live=False
        th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            r=run.run_one(g,protocol()['trials'][0],'probe-sampler')
            assert r['completed'] and r['final']=='OK'
            sample=load(HERE/'incoming.json')
            assert sample['temperature']==sample['seed']=='omitted' and sample['reasoning_effort']=='xhigh'
        finally:g.shutdown();th.join(3)
def main():
    if 'live' not in sys.argv:
        verify_incoming()
        sampling_lock()
        return
    spec=sampling_lock()
    sample=load(HERE/'incoming.json')
    for idx in spec['run_order']:
        code='native-entry-'+idx
        dest=HERE/'secondary'/(code+'.json')
        if dest.exists():continue
        original=load(HERE/'receipts'/(idx+'.json'))
        req=load(HERE/'captures'/idx/'input-01.json')
        assert sha(compact(req).encode())==original['calls'][0]['payload_hash']
        assert sample['temperature']==sample['seed']=='omitted'
        del req['seed'],req['temperature']
        wait_idle()
        print(datetime.now().isoformat(timespec='seconds'),code,'begin',flush=True)
        result=call(code,req,60)
        save(dest,result)
        print(result['finish'],result['wall_s'],[t['name'] for t in result['proposed']],flush=True)
if __name__=='__main__':main()
