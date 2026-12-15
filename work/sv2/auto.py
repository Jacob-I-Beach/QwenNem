"""Secondary policy. Real session tool collection; fixed app-triggered finish for recognized count records.
Keep the first study immutably frozen. Never overwrite a primary trial."""
import driver
from driver import *
from checker import parse
from grade import flag
ORDER2=['01D','01B','02B','02D','03D','03B','04B','04D','05D','05B','07B','07D']
def design():
    p={'date':'2026-12-12','why':'After the first 16 primary sessions, no fast route had selected its own final reasoning stage. A fast draft also contradicted its own correct first line. Run an additional sensitivity check on the new policy, leaving existing trials unchanged.',
    'scope':'Exploratory, 12 fresh sessions with six already exposed prompts from four families. Both scope-of-overhead cases, two other numeric domains and one pair with and without note evidence. No independent transfer or causal deployment claim. Selected after seeing some misses.',
    'intervention':'Same B and D settings and seeds. When the model offers an immediate final response to a complete observed count ticket, the app requests the existing separate Extra High answer step itself. No answer key, no new facts, same 90-second budget including prior output. Compare early proposals, answer-step proposals, checks, delivery, time and regressions. A model-instigated transition remains allowed. D retains the original draft checker.',
    'frozen_primary':digest((OUT/'protocol.json').read_bytes()),'script_hash':digest(Path(__file__).read_bytes()),'order':ORDER2}
    dest=OUT/'automatic-protocol.json'
    if dest.exists():assert load(dest)==p
    else:save(dest,p)
original_generate=driver.generate
def automatic(g,q,phase):
    wire,msg,action,finish=original_generate(g,q,phase)
    if phase=='collect' and finish=='stop' and not action and msg.strip(' .!*"')!='READY_FOR_ANSWER':
        raw=[m['content'] for m in q['messages'] if m['role']=='tool']
        observed=[g.case['prompt']]+list(strings(raw))
        if parse(observed):
            g.flags['early_draft']=msg;g.flags['early_s']=clock(g);g.flags['app_trigger']=True
            # Pass an internal control token to the same native gateway, never to the user.
            return wire,'READY_FOR_ANSWER',False,'stop'
    return wire,msg,action,finish
def run_auto():
    assert all((HERE/'receipts'/(k+'.json')).exists() for k in TRIALS)
    lock();design()
    dest=HERE/'second';dest.mkdir(exist_ok=True)
    driver.generate=automatic
    true_save=driver.save
    def write(p,obj):
        if p.parent==HERE/'receipts':
            assert obj['id'] in ORDER2
            p=dest/p.name
            assert not p.exists()
        true_save(p,obj)
    driver.save=write
    with nt.QuietServer(('127.0.0.1',0),Gateway) as g:
        g.live=True;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for ident in ORDER2:
                if (dest/(ident+'.json')).exists():continue
                if (HERE/'pause').exists():break
                for _ in range(90):
                    if game():raise RuntimeError('Game active')
                    if idle():break
                    time.sleep(1)
                assert idle()
                r=run_one(g,ident)
                assert not r['errors'] and not r['changed_files'] and not r['game_seen']
                assert len(r['calls'])==r['engine_events_in_interval']>0
                assert r['wall_s']>=90 or r['question'] or (r['native_state']=='completed' and r['final'])
                log('SECOND',ident,r['flags'].get('app_trigger'),r['flags']['handoff'],flag(ident[:2],r['final']))
        finally:g.shutdown();th.join(4)
    log('Finished additional sessions')
if __name__=='__main__':
    if 'live' in sys.argv:run_auto()
    else:design()
