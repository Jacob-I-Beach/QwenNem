"""Opt-in R4 trial on this PC. Free prompts and fixed read-only synthetic cases are kept separate."""
from base28 import *
import benchmark28 as b,stream28,handoff28
r=b.rt
def run(tag,demo):
    r.check();r.bind(tag)
    cards=read(OUT/'test-inputs.json')['subjects']
    print('Local trial —',tag,'— fresh context for each message.')
    print('Ordinary prompts have no tools. /direct and /high change effort.')
    print('/case 06 tests the synthetic lookup. /first 06 and /last 06 reverse the supplied record order.')
    print('/probe 5 measures a first decision. /recover 5 enables one bounded retry for an empty or malformed handoff. /quit restores ordinary serving.')
    def ask():
        try:return input('> ').strip()
        except (EOFError,KeyboardInterrupt):return '/quit'
    msg='Reply with only the final three digits of the reference XR-8371.'if demo else ask()
    if not msg or msg=='/quit':return
    effort='none'
    with tempfile.TemporaryDirectory(prefix='r4-lab-',ignore_cleanup_errors=True)as loc:
        p=Path(loc).resolve(strict=True);assert p.parent==Path(tempfile.gettempdir()).resolve(strict=True)
        with r.st.reserve('demo'if demo else'opt-in'),r.use(p/'live',tag)as z:
            while msg and msg!='/quit':
                if msg in ['/direct','/high']:
                    effort='none'if msg=='/direct'else'xhigh'
                    print('Effort on ordinary prompts',effort)
                elif re.fullmatch(r'/(probe|recover) ([0-9]|1[0-7])',msg):
                    item=handoff28.fixtures()[int(msg.split()[1])]
                    print(item['prompt'],flush=True)
                    y=stream28.generate(z,item)
                    print('Completed operations',[(j['name'],j['valid'])for j in y['ops']])
                    print('Planning phrases',y['thinking']['intent'],'draft markers',y['thinking']['tool_markup'],'first decision correct',y['success'])
                    if msg.startswith('/recover'):
                        if handoff28.eligible(item,y,len(y['ops']),False):
                            retry=handoff28.direct(z,item,True)
                            print('Fresh request · no draft text reused. Tools',[(v['name'],v['valid'])for v in retry['ops']])
                            print('Answer',retry['answer']or'(none)','supported and correct',retry['delivered'])
                        else:print('No recovery needed or eligible. This probe ends at the first decision.')
                elif re.fullmatch(r'/(case|first|last) \d{1,2}',msg):
                    op,k=msg.split();card=cards.get(k.zfill(2))
                    if card is None:print('Pick a case from 00 to 63.')
                    else:
                        mode={'/case':'lookup','/first':'target-first','/last':'target-last'}[op]
                        print('Synthetic case · direct ·',b.target(card,card['target']),flush=True)
                        if mode!='lookup':
                            j=card['target']if mode=='target-first'else 1-card['target']
                            print('First record',card['records'][j]);print('Second record',card['records'][1-j])
                        row,_=b.attempt(z,card,mode)
                        for v in row['actions']:print('Call',v['name'],v['arguments'],'→',v['receipt'])
                        print('Model reply',row['answer']or'(none)');print('Expected',card['values'][card['target']])
                else:
                    r.srv.boundary(z,True)
                    q=dict(model='qwen4-local',messages=[b.user(msg)],temperature=0,seed=45027,max_tokens=48 if demo else 2048,reasoning_effort=effort,chat_template_kwargs=dict(enable_thinking=effort!='none'))
                    if effort!='none':q['thinking_budget']=1450
                    v=z['call']('/v1/chat/completions',q,timeout=240)['choices'][0]
                    text=v['message'].get('content')or''
                    print(text or 'No final answer arrived.',flush=True)
                    if demo:
                        case,_=b.attempt(z,cards['06'],'lookup')
                        save(OUT/'trial.json',dict(tag=tag,request=msg,answer=text,stop=v['finish_reason'],case=case,engine=z['config']['engine'],binding=z['config']['binding']))
                        print(case['stop'],case['exact'],flush=True);break
                msg=ask()
if __name__=='__main__':run('upper'if '--upper'in sys.argv else 'r3'if '--r3'in sys.argv else 'r4','--demo'in sys.argv)
