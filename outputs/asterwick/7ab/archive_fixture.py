"""Synthetic record generator from Studio C2.4. Only the text component is used."""
import hashlib, json

def archive():
    zones=['ridge','marsh','grove','cove','hill','park','bay','ford','mill','coast']
    status=['started','paused','inspected','scheduled','reported','delayed','completed']
    body=[]
    for i in range(6400):
        body.append(f"Record {71000+i} | {zones[(i*17+3)%10]} | {status[(i*13+1)%7]} | {12+(i*7)%83} crates | routine dispatch. No special handling.\n")
    lo=5200
    d=body[:lo]
    rows=[
      "Signed dispatch register, opening section. Route MARIGOLD uses port Dover. Route JUNIPER uses port Perth.",
      "Signed dispatch register, middle section. Route JUNIPER has gate 64. Route MARIGOLD has gate 27.",
      "Signed dispatch register, closing section. Route MARIGOLD uses vessel Swan. Route JUNIPER uses vessel Crane."
    ]
    slots=[int(lo*frac)for frac in (.035,.50,.96)]
    for idx,s in reversed(list(zip(slots,rows))):d.insert(idx,"\n"+s+"\n\n")
    text=''.join(d)
    return text

def request(label):
    text=archive()
    if label in ('revision','after_revision'):
        text=text.replace('port Dover.','port Milan.')
    second=label in ('new_route','after_revision')
    route='JUNIPER' if second else 'MARIGOLD'
    run=dict(opening='A',new_route='C',revision='A',after_revision='D')[label]
    expected='perth 64 crane' if second else ('milan 27 swan' if label=='revision' else 'dover 27 swan')
    question=f"\nIndependent reading {run}. For route {route} join the port, gate number and vessel across all three signed sections. Respond with just the three values in that order separated by spaces. No punctuation."
    ms=[dict(role='system',content='Use the signed dispatch register. Keep the supplied order of output fields.'),
        dict(role='user',content=text+question)]
    return dict(model="qwen4-local",messages=ms,temperature=0,max_tokens=32,stream=False,reasoning_effort="none",
                chat_template_kwargs=dict(enable_thinking=False)),expected

def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
