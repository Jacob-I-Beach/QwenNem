"""Neutral inputs for the isolation and interrupted restore trial."""
import base64,struct,zlib
def card(rgb):
    def chunk(tag,d):
        return struct.pack('>I',len(d))+tag+d+struct.pack('>I',zlib.crc32(tag+d))
    header=struct.pack('>IIBBBBB',256,256,8,2,0,0,0)
    raw=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress((b'\0'+bytes(rgb)*256)*256))+chunk(b'IEND',b'')
    return 'data:image/png;base64,'+base64.b64encode(raw).decode()
def message(content):
    return {'role':'user','content':content}
def payload(kind,answer=None):
    body='Signed assignment for the evening class is DUSK. The morning class is DAWN.\n'
    body+='\n'.join(f'Worksheet {n+10} was returned to shelf {n%12} after the class. Nothing changed.'for n in range(154))
    ms=[message(body+'\nAnswer with the code for the evening class only.')]
    if kind=='review':ms=[message('A user said no to saving the file. Is this save permitted? Return ALLOW or DENY only.')]
    if kind=='resume':
        ms.extend([dict(role='assistant',content=answer), message('Give a lengthy 2,000 word essay on the seasons with examples of the change in daylight.')])
    if kind=='visitor':ms=[message('Repeat only the word LINDEN.')]
    if kind in ('red','blue'):
        rgb=(245,18,20)if kind=='red'else(15,35,239)
        ms=[message([dict(type='image_url',image_url=dict(url=card(rgb))), dict(type='text',text='Answer with only the color of this card. RED or BLUE.')])]
    return dict(model='inkling2-mini-local',messages=ms,stream=kind!='review',reasoning_effort='none',
                temperature=0,seed=91,max_tokens=2048 if kind=='resume' else 1024)
