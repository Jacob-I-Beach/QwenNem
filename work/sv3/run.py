from routes import *
import threading,time,sys,os
def offline():
    # Distinct, deliberately unrelated demo values. Never use model outputs from these tests for scores.
    import copy
    archive=copy.deepcopy(JOBS)
    try:
        for k in ('01','02'):
            JOBS[k]['prompt']='Small test\nCombined limit 41 g\nSecond combined limit 52 g\nFixed overhead 5 g\nEach bill uses 6 g\nProposed count 7\n'+COUNT
        JOBS['04']['files']['quote.csv']='unit,per_item,fixed,total_cap,second_total_cap,requested\ncents,6,5,41,52,7\n'
        JOBS['11']['files']['gallery.ini']='step=2\n'
        run(False,['01S','02S','01H','02F','04S','11S','09A'])
    finally:JOBS.clear();JOBS.update(archive)
def run(live,seq):
    if live:
        from precommit import commit
        commit()
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway) as g:
        g.live=live;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for ident in seq:
                if live:
                    assert ident in TRIALS
                    if (HERE/'receipts'/(ident+'.json')).exists():continue
                    if (HERE/'pause').exists():break
                    for _ in range(110):
                        if n.game():raise RuntimeError('Another GPU workload started.')
                        if n.idle():break
                        time.sleep(1)
                    if not n.idle():raise RuntimeError('Busy service')
                r=n.run_one(g,ident)
                f=r['flags']
                n.log(ident,'route',f.get('route'),f.get('handoff'),f.get('rendered'),r['errors'])
                assert not r['errors']
                if live:
                    assert not r['game_seen'] and len(r['calls'])==r['engine_events_in_interval']>0
                    assert r['wall_s']>=90 or r['question'] or (r['native_state']=='completed' and r['final'])
                else:
                    if ident=='01S':assert f['rendered'] and f['verification']['conflicting'] and not f['handoff']
                    if ident in ('02S','01H','04S'):assert f['rendered'] and f['handoff']
                    if ident=='02F':assert f['accepted']
                    if ident=='11S':assert r['files_after']['gallery.ini']=='step=7\n' and r['changed_files']==['0/gallery.ini']
                    if ident=='09A':assert r['final']=='Archive received'
        finally:g.shutdown();th.join(4)
    n.log('LIVE DONE' if live else 'Offline tests passed')
if __name__=='__main__':
    if sys.argv[1]=='smoke':offline()
    elif sys.argv[1]=='live':run(True,TRIALS)
