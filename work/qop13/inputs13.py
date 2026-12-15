"""Write synthetic request templates for independent reconstruction. No inference."""
from paths13 import *
import test13 as t,archives13 as a,long13 as ll,gzip
def material():
    parts={}
    def capture(z,tag,messages,cap,*args,**kwargs):
        parts[tag]=[messages[-1]['content'],cap]
        return dict(cache=999999,prompt_tokens=7000,input_count=4096,answer='placeholder')
    initial=t.send
    try:
        t.send=capture
        t.primer({})
        t.append_sequence({},[],None)
    finally:t.send=initial
    parts.update(warm=[t.b.FOCUS,50],verify1=[ll.VERIFY,64],audit1=[a.QUESTION,60],write1=[ll.WRITE,384],gen1=[t.b.LONG,256])
    save(OUT/'messages.json',dict(parts=parts,system=t.b.doc.SYSTEM,defaults=t.b.reply([],1),
        context=160,memo=32,baseline={str(k):digest(v.encode())for k,v in t.b.documents().items()}))
if __name__=='__main__':material()
