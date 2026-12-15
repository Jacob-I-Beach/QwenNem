"""Audit performance of the additional matched-path attempt without replacing the first run."""
from base11 import *
import score11,analyze11
def run():
    r=read(H/'repeat/05E.json')
    d=read(OUT/'protocol.json')['cases']['05']
    analyze11.check_tag('05E',r,d)
    observed=read(H/'runs/05C.json')
    assert r['events'][0]['views'][0]['context_receipt']['workspace']==observed['events'][0]['views'][0]['context_receipt']['workspace']
    checks=score11.execute(r,d,'05');grade=score11.evaluate(r,d,checks)
    orig=read(H/'runs/05E.json')
    save(OUT/'repeat.json',dict(receipt=r,checks=checks,grade=grade,first_request_repeated=orig['events'][0]['calls'][0]['sha256']==r['events'][0]['calls'][0]['sha256'],
        note='Matched-path diagnostic only. Original 05E retained in main table. The repeat shares the visible path with 05C after the disk guard pause.'))
    print('Repeat',grade['completed'],grade['write_targets'],grade['seconds'])
if __name__=='__main__':run()
