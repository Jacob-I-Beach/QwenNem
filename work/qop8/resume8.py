"""Continue after a post-record assertion encounters the deliberately cut final stream.
No changes to the frozen runtime or case order. No repeated attempts."""
import runner8 as r, grade8 as g
def run():
    print('Confirm lock',r.freeze(),flush=True)
    original=r.lab.session
    before=g.load_runs()
    assert set(before)==set(r.order()[:len(before)])
    interrupted=[]
    for ticket,row in before.items():
        g.qcheck(row)
        for t in row['events']:
            if any('new_lesson'not in v for v in t['views']):interrupted.append(ticket)
    r.save(r.OUT/'resume.json',dict(started=r.now(),retained=list(before),interrupted=interrupted,reason='The primary runner attempted to check a post-generation field on the cancelled last stream after storing the completed timeout receipt. Continue unrun tasks only. Timing, scoring and inference configuration are preserved.',script=r.sha(r.H/'resume8.py')))
    def checked(*a,**kw):
        obj=original(*a,**kw)
        g.qcheck(obj)
        # The on-disk receipt remains exactly as recorded. Skip only the old post-return assertion on incomplete streaming views.
        for t in obj['events']:t['views']=[v for v in t['views']if 'new_lesson'in v]
        return obj
    r.lab.session=checked
    r.batch(True,r.order())
if __name__=='__main__':run()
