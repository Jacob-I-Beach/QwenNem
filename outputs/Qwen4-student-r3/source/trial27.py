"""Local, opt-in R3 inference at the workbench. No network tools or memory. Does not modify the Desktop selector."""
from base27 import *
import runtime27 as r
def try_model(tag,demo):
    assert tag in ('complete','final','original')
    r.check();q=r.bind(tag)
    assert sha(q.parent/'weights.q8')==read(OUT/'exports'/(tag+'.json'))['file']
    print('Loaded configuration for',tag,'. Each request starts fresh. Type /quit to exit.',flush=True)
    prompt='Return only the last three characters of the inventory key WK-581.'if demo else input('Ask R3 > ')
    if prompt.strip()in ('','/quit'):return
    with tempfile.TemporaryDirectory(prefix='trial27-',ignore_cleanup_errors=True)as x:
        base=Path(x).resolve(strict=True);assert base.parent==Path(tempfile.gettempdir()).resolve()
        with r.st.reserve('demo'if demo else'trial'),r.use(base/'local',tag)as z:
            while True:
                r.srv.boundary(z,True)
                body=dict(model='qwen4-local',messages=[dict(role='user',content=prompt)],temperature=0,seed=45027,
                          max_tokens=32 if demo else 2048,reasoning_effort='none',chat_template_kwargs={'enable_thinking':False})
                a=z['call']('/v1/chat/completions',body,timeout=240)['choices'][0]
                answer=a['message']['content'];print(answer,flush=True)
                if demo:
                    save(OUT/'launcher-check.json',dict(request=prompt,reply=answer,finish=a['finish_reason'],binding=z['config']['binding'],model=tag))
                    break
                prompt=input('Ask R3 > ')
                if prompt.strip()in ('','/quit'):break
if __name__=='__main__':try_model('final'if '--final-only'in sys.argv else'complete','--demo'in sys.argv)
