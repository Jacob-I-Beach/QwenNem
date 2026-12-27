"""Offline synthetic dispatch record generator. No network, model, or personal files."""
import json
from hashlib import sha256


def archive(revised=False):
    zones=['ridge','marsh','grove','cove','hill','park','bay','ford','mill','coast']
    status=['started','paused','inspected','scheduled','reported','delayed','completed']
    body=[]
    for i in range(5200):
        body.append(f"Record {71000+i} | {zones[(i*17+3)%10]} | {status[(i*13+1)%7]} | {12+(i*7)%83} crates | routine dispatch. No special handling.\n")
    lo = len(body)
    d=body[:lo]
    rows=[
      "Signed dispatch register, opening section. Route MARIGOLD uses port Dover. Route JUNIPER uses port Perth.",
      "Signed dispatch register, middle section. Route JUNIPER has gate 64. Route MARIGOLD has gate 27.",
      "Signed dispatch register, closing section. Route MARIGOLD uses vessel Swan. Route JUNIPER uses vessel Crane."
    ]
    slots=[int(lo*frac)for frac in (.035,.50,.96)]
    for idx,s in reversed(list(zip(slots,rows))):d.insert(idx,"\n"+s+"\n\n")
    text=''.join(d)
    return text.replace("port Dover.","port Milan.") if revised else text


def digest(text):
    return sha256(json.dumps(text,sort_keys=True).encode()).hexdigest()[:16]


if __name__ == "__main__":
    print(archive(), end="")
