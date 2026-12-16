"""Opt-in, local R2 weight check on the original lab machine. Uses no tools or private profile data."""
from base26 import *
import serving26 as s,tempfile
def verify():
    pick=read(OUT/'selection.json')
    assert pick['chosen']=='r2'
    assert sha(s.binding('r2').parent/'weights.q8')==pick['weights']
    assert sha(s.BIN)==read(OUT/'measure-build.json')['digest']
    print('R2 overlay verified. The daily files remain the reference.',flush=True)
def run(demo):
    verify()
    print('This checks the weights alone. Each prompt starts fresh, without tools or memory. Enter /quit to return to normal serving.',flush=True)
    if not demo:
        prompt=input('First request > ')
        if prompt.strip() in ['','/quit']:return
    else:prompt='In the token AX-7532, which two digits are at the end? Reply only with those digits.'
    with tempfile.TemporaryDirectory(prefix='qwen-r2-lab-',ignore_cleanup_errors=True)as x:
        root=Path(x).resolve();assert root.parent==Path(tempfile.gettempdir()).resolve()
        with s.st.reserve('demo'if demo else'opt-in'),s.use(root/'model','r2')as z:
            while True:
                s.s.boundary(z,True)
                q=dict(model='qwen4-local',messages=[dict(role='user',content=prompt)],temperature=0,seed=30626,
                       max_tokens=64 if demo else 2048,reasoning_effort='none',chat_template_kwargs=dict(enable_thinking=False))
                v=z['call']('/v1/chat/completions',q,timeout=240)
                text=v['choices'][0]['message'].get('content','')
                print(text,flush=True)
                if demo:
                    save(OUT/'trial-check.json',dict(id='demo',prompt=prompt,reply=text,usage=v['usage'],overlay=z['config']['binding'],engine=z['config']['engine'],stop=v['choices'][0]['finish_reason']))
                    break
                prompt=input('Request > ')
                if prompt.strip() in ['','/quit']:break
if __name__=='__main__':
    if '--verify'in sys.argv:verify()
    else:run('--demo'in sys.argv)
