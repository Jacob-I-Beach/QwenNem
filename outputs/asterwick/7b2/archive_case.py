"""Synthetic, chronological ledger. Fixed revisions are part of the input."""
import hashlib,json

def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()

def archive(revision=0,short=False):
    n=1660 if short else 5100
    categories='oak plum ash fir elm ivy'.split()
    places='West East South North'.split()
    lines=[f"Lot {29000+i} | {categories[i%6]} | section {places[i%4]} | tray {20+i%70} | tag archived. No transfer requested.\n" for i in range(n)]
    current=('Fern','Lime','Mint')[revision]
    lines.insert(119,f'\nSigned assignment. Tray group ALPHA goes to {current}. Tray group BRAVO goes to Red. Signed assignments supersede proposed transfers.\n')
    lines.insert(n//2,'\nIndex. Tray group BRAVO has key 27. Tray group ALPHA has key 83.\n')
    lines.append('\nReceipt. ALPHA carrier is Gray. BRAVO carrier is Gold. A transfer of both to Blue was declined.\n')
    return ''.join(lines)
def request(job,first=None,short=False):
    version,target=job
    code=('fern','lime','mint')[version]
    subject='BRAVO' if target=='alt' else 'ALPHA'
    expected='red 27 gold' if subject=='BRAVO' else code+' 83 gray'
    text=archive(version,short)+f'\nFor {subject} give its signed destination, key and carrier in that order. Return only those three values separated by one space.'
    messages=[dict(role='system',content='You manage a nursery. Use the signed records and preserve exact labels.'),dict(role='user',content=text)]
    if target=='continue':
        messages.extend([dict(role='assistant',content=first or code.title()+' 83 Gray'),
                         dict(role='user',content='Give just the key for that same group.')])
        expected='83'
    if target=='detour':
        messages=[dict(role='user',content='Output only the word BELL.')]
        expected='bell'
    return dict(model='qwen4-local',messages=messages,temperature=0,max_tokens=88,stream=False,reasoning_effort='none',
                chat_template_kwargs=dict(enable_thinking=False)),expected
STEPS=[(0,'first'),(0,'alt'),(0,'continue'),(0,'detour'),(1,'first'),(1,'alt'),(1,'continue'),(0,'rollback'),(1,'revisit')]
SMALL=STEPS+[(2,'first'),(2,'alt'),(2,'continue'),(1,'rollback'),(0,'rollback'),(2,'revisit')]
