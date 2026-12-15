from driver import *
def run(mode,ids):
    assert mode in ('live','smoke')
    if mode=='live':
        assert all((HERE/'smoke'/(k+'.json')).is_file() for k in ('01A','01B','01C','01D','07D','09B','11B'))
        lock()
    with nt.QuietServer(('127.0.0.1',0),Gateway) as g:
        g.live=mode=='live';th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for i in ids:
                if g.live:
                    if (HERE/'receipts'/(i+'.json')).exists():continue
                    assert i in TRIALS
                    if (HERE/'pause').exists():break
                    for _ in range(90):
                        if game():raise RuntimeError('Game active. Holding at next case.')
                        if idle():break
                        time.sleep(1)
                    if not idle():raise RuntimeError('Engine occupied.')
                r=run_one(g,i)
                assert not r['errors'],r['errors']
                if g.live:
                    assert len(r['calls'])==r['engine_events_in_interval']>0 and not r['game_seen'],i
                    assert not r['changed_files'],r['changed_files']
                    assert r['wall_s']>=90 or r['question'] or (r['native_state']=='completed' and r['final']),i
                else:
                    print(i,r['flags'].get('handoff'),r['final'][:100],r['question'],flush=True)
                    if i[:2]=='01':
                        assert r['final'].startswith('Max 213' if i[-1] in 'CD' else 'Max 230')
                        assert r['flags']['handoff']==(i[-1] in 'BD')
                    if i=='07D':assert r['flags']['verification']['status']=='consistent'
                    if i=='09B':assert r['final']=='Receipt OK'
                    if i=='11B':assert r['question']
        finally:g.shutdown();th.join(4)
    log('Finished',mode)
if __name__=='__main__':
    run(sys.argv[1],sys.argv[2:] or (TRIALS if sys.argv[1]=='live' else ['01D','07D','09B','11B','01A','01B','01C']))
