"""Post hoc diagnostic. Reuse each observed conversation prefix verbatim except for background records."""
from long29 import *
def prepare_control():
    short=document([],0,0)
    assert all(t in short for frac,t in records)
    return pin(OUT/'short-plan.json',dict(driver=sha(H/'short29.py'),primary=sha(OUT/'long-plan.json'),body=short,
       note='Exploratory after the R4 long-input miss. All eight selected entries and the opening text remain, with unrelated rows and padding removed. No answer is appended to the query. Reuse the preceding answers from each actual long session as a fixed history. Read-only direct setting and reset before each continuation. Only compare within a given history. No change to earlier grades.'))
def go_control():
    prepare_control()
    histories={k:read(OUT/f'long-{k}.json')['replies']for k in 'AB'}
    short=read(OUT/'short-plan.json')['body']
    with r.st.reserve('short')as root:
        for tag in ['A','B']:
            version,_=mapping(tag);out=[];known={}
            path=root/tag
            with r.use(path,version,split=False)as z:
                for key,trajectory in histories.items():
                    msgs=[dict(role='system',content=length20.SYSTEM)]
                    for j,(msg,want) in enumerate(questions):
                        msgs.append(dict(role='user',content=short if j==0 else msg))
                        captured=digest(enc(msgs))
                        if captured not in known:
                            m=run20.request(z,key+str(j),msgs,False,192,reset=True,timeout=90)
                            item=dict(m,turn=j,history=key,matching_histories=[key],exact=m['text'].strip()==want,
                              fields=re.findall(r'\b(?:[A-Z]{2}-\d+|\d+)\b',m['text'].upper())==want.split())
                            out.append(item);known[captured]=item
                            print(tag,key,j,m['input'],m['text'][:75],item['exact'],now(),flush=True)
                        else:known[captured]['matching_histories'].append(key)
                        msgs.append(dict(role='assistant',content=trajectory[j]['text']))
            save(OUT/f'short-{tag}.json',run20.record(path,out))
if __name__=='__main__':
    if '--live'in sys.argv:go_control()
    else:print(prepare_control())
