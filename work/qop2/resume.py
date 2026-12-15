"""Start a fresh drafting cohort with the same frozen inputs. Keep earlier interruption separate."""
from run import *
def resume():
    selfcheck();lock();available()
    prior=HERE/'runs/primary'
    assert read(prior/'parity-0.json')['valid']
    assert (prior/'restored.json').exists()
    dest=HERE/'runs'/'draft-restart';dest.mkdir(parents=True,exist_ok=False)
    save(OUT/'restart.json',dict(reason='Drive reserve below 750 MiB at the boundary after warm-up of mailbox-1. Previous release-1 has 20 unpaired baseline observations. All 80 drafting-off runs passed. Restore the daily model, remove just this session’s Cargo release intermediates, and repeat the full drafting-on block.',
                  time=utc(),disk_free=shutil.disk_usage('C:/').free,script=sha(HERE/'resume.py'),change='None to protocol inputs or measurement. Repeat only the full MTP 1 cohort. Earlier incomplete cohort remains outside matched scores.'))
    before=daily()
    assert not before['busy'] and not before['loading'] and not before['unloaded'] and not api(PUBLIC,'/health').get('waiting')
    try:
        log('Releasing idle daily engine for MTP replication')
        assert api(PUBLIC,'/api/unload',{},timeout=180)['success']
        trial(dest,1,ORDER)
    finally:
        restored=warm()
        save(dest/'restored.json',dict(before=before,after=restored,at=utc()))
        log('NO MORE STUDY INFERENCE',restored)
if __name__=='__main__':resume()
