"""Preflight extension for brand new artifacts absent from the initial manifest. No change to inputs or scoring."""
from base10 import *
import driver10,judge10,tasks10
def lock():
    # JSON round trips the enumerated cost tuples as arrays. Compare the canonical serialized representation.
    def compare(p,data):
        prior=read(p);prior.pop('created');assert enc(prior)==enc(data)
        return sha(p)
    judge10.frozen=compare
    return frozen(OUT/'capture.json',dict(protocol=judge10.lock(),script=sha(H/'capture10.py'),reason='Before live generation, retain the requested new module after the turn for independent tests. Prior recorder copied only files initially present. No model-visible change or grade change.'))
def main():
    print('Locked',lock(),flush=True)
    lab=driver10.lab
    original=lab.redact
    def capture(t,root,w):
        if t['ticket'][:2]=='02':
            p=w/'paired.py'
            if p.is_file() and not p.is_symlink()and p.resolve().parent==w and p.stat().st_size<=8192:
                t['files'][p.name]=p.read_text(encoding='utf8',errors='replace')
        return original(t,root,w)
    lab.redact=capture
    assert driver10.n.idle() and not driver10.n.game()
    driver10.batch(True,tasks10.ORDER,tasks10.TASKS)
if __name__=='__main__':main()
