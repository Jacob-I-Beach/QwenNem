"""Preserve a complete interrupted prefix, remeasure the entire affected block.
Only add retry to the Windows receipt commit, no changes to scoring or model requests."""
from paths16 import *
import fixed16
def reliable(p,v):
    for i in range(40):
        try:return save(p,v)
        except PermissionError:time.sleep(.15)
    return save(p,v)
def run():
    orig=H/'runs/fixed'
    p=orig/'learned'
    temp=p/'visible.json.creating'
    prefix=read(temp);ledger=[json.loads(line)for line in(p/'usage.json').read_bytes().splitlines()]
    assert prefix[:-1]==read(p/'visible.json') and len(prefix)==len(ledger)==65
    for x,y in zip(prefix,ledger):assert(x['prompt'],x['out'])==(y['prompt_tokens'],y['completion_tokens'])
    save(OUT/'partial-fixed.json',dict(rows=prefix,receipt_sha=sha(temp),ledger_rows=len(ledger),before=read(orig/'before.json'),restored=read(orig/'restored.json'),detail='The first learned block stopped before the temporary measurement file became the main receipt. Both files parsed, the pending copy added exactly one complete request and matched the ledger. The exact Windows error was not retained. Kept out of primary results. Rerun the full learned and remaining stock condition in a separate run folder. Retry only transient receipt permission failures.'))
    second=H/'resume'
    for tag in ('noop','direction'):
        done=read(orig/tag/'done.json')
        assert done['sha']==sha(OUT/f'fixed-{tag}.json')
        save(second/'fixed'/tag/'done.json',done)
    fixed16.l.st.ROOT_BENCH=second
    fixed16.save=reliable
    fixed16.run()
    rows=read(OUT/'fixed-learned.json')['rows'][:len(prefix)]
    assert all(q['input_sha']==v['input_sha']for q,v in zip(rows,prefix))
    matches=sum(x['reply_sha']==y['reply_sha']for x,y in zip(rows[1:],prefix[1:]))
    save(OUT/'fixed-recovery.json',dict(shared=64,identical_replies=matches,retained=sha(OUT/'partial-fixed.json'),script=sha(H/'resume16.py'),before=read(second/'fixed/before.json'),restored=read(second/'fixed/restored.json')))
    print('Repeated prefix matches',matches,flush=True)
if __name__=='__main__':run()
