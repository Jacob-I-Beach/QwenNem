"""Continue only unanswered transfer tasks after an interrupted streaming response."""
import runner8 as r,transfer8 as t
def run():
    original=r.lab.session
    print('Transfer lock',t.lock())
    def checked(*args,**kwargs):
        obj=original(*args,**kwargs)
        for row in obj['events']:
            for v in row['views']:
                if 'transfer'not in v:
                    assert row['stop']=='deadline' and v==row['views'][-1] and row['calls'][-1]['engine']['finish']=='cut'
            row['views']=[v for v in row['views']if 'transfer'in v]
        return obj
    r.lab.session=checked
    t.run()
if __name__=='__main__':run()
