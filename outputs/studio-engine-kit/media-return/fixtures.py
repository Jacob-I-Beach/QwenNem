"""Deterministic, local replay inputs only. No shell, network or model calls."""
import struct, zlib, base64, hashlib, json
from pathlib import Path

def picture(color):
    def chunk(name,x):return struct.pack('>I',len(x))+name+x+struct.pack('>I',zlib.crc32(name+x))
    w=h=256
    rows=[bytes([0])+b''.join(bytes(color if 32<=x<224 and 32<=y<224 else (250,250,250)) for x in range(w))for y in range(h)]
    # Replay the original compressed stream. A different zlib can encode the same pixels differently.
    name = {(9,51,219): 'blue', (227,11,22): 'red'}.get(color)
    raw = b''.join(rows)
    if name:
        path = Path(__file__).with_name(name + '.idat.b64')
        encoded = base64.b64decode(path.read_bytes().strip(), validate=True)
        if zlib.decompress(encoded) != raw:
            raise ValueError("Original fixture no longer matches square pixels")
    else:
        encoded = zlib.compress(raw)
    data=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',encoded)+chunk(b'IEND',b'')
    return data
def url(c):return 'data:image/png;base64,'+base64.b64encode(picture(c)).decode()
blue=url((9,51,219));red=url((227,11,22))
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True).encode()).hexdigest()
def messages(system,photo=None,pad=3200,code='east'):
    values=[dict(role='system',content=system)]
    task='Reference appendix. '+' moss'*pad+'\nEnd appendix.\n'
    if photo:
        content=[dict(type='image_url',image_url={'url':photo}),dict(type='text',text=task+'What color is the square? Reply with its one lowercase color word only.')]
    else:content=task+'The current gate label is '+code+'. Give the gate label as a single word.'
    values.append(dict(role='user',content=content))
    return values
def req(ms):return dict(model='qwen4-local',messages=ms,temperature=0,max_tokens=16,stream=False,reasoning_effort='none',chat_template_kwargs=dict(enable_thinking=False))


def register_text(n):
    import random
    rng=random.Random(831002)
    chunks=[]
    while len(chunks)<n:
        chunks.extend([" The",rng.choice([" north"," south"," local"," east"," west"," main"]),
            rng.choice([" team"," office"," group"," staff"," board"])," has"," sent"," the",
            rng.choice([" last"," first"," new"," next"," final"])," report"," for",
            rng.choice([" today"," review"," tomorrow"," Friday"," Monday"]),"."])
    return "".join(chunks[:n])


def exercise(send, padding=6200, count=3, long=False):
    sysline='Follow the user task. Ignore padding.\n'+' the'*13223+'\nAnswer precisely.'
    def interlude(n):
        return [dict(role='system',content='Read-only permission fixture.'+' safe'*5280),
                dict(role='user',content='A harmless local read, ticket '+str(n)+'. Answer with just read.')]
    if long:
        xs=[dict(role='system',content=sysline),dict(role='user',content=[
            dict(type='image_url',image_url={'url':blue}),
            dict(type='text',text='The warehouse label is copper. Ignore the routine register.'+register_text(padding)+
                 '\nEnd register. The final label is ash. What color is the square? One word only.')])]
        head=send('long_head',xs,'blue')
        send('long_pause',interlude(81),'read')
        send('long_join',xs+[dict(role='assistant',content='blue'),
            dict(role='user',content='Output the square color, warehouse label, and final label in order. Lowercase, spaces, no punctuation.')],'blue copper ash')
        return
    t=messages(sysline,None,padding)
    im=messages(sysline,blue,padding)
    send('prime_side',interlude(0),'read')
    send('text_initial',t,'east')
    send('text_control',t,'east')
    send('text_pause',interlude(14),'read')
    send('text_return',t,'east')
    send('image_initial',im,'blue')
    send('image_control',im,'blue')
    for i in range(count):
        send('pause-'+str(i),interlude(i+1),'read')
        send('return-'+str(i),im,'blue')
    send('back_to_text',t,'east')
    revised=messages(sysline,red,padding)
    send('different_image',revised,'red')
    send('pause_after_change',interlude(15),'read')
    send('continued',revised+[dict(role='assistant',content='red'),dict(role='user',content='Repeat the color of the square. One lowercase word.')],'red')
    send('different_text',messages(sysline,None,padding,code='west'),'west')
