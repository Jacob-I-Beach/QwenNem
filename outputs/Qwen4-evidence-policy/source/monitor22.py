"""Shadow only. Review repeated interactions at model decision boundaries. No mutation, blocking or clock benefit."""
from base22 import *
READ={'read_file','glob','list_directory','workspace_inventory','read_source','search_sources','compute_check','search_notes','grep_search'}
class Monitor:
    def __init__(self):
        self.history={};self.key=None;self.count=0
    def observe(self,batch):
        updates=[];names=[];identical=True
        for name,args,result in batch:
            if name not in READ:
                self.history.clear();self.key=None;self.count=0;return False
            key=(name,stable(args));names.append(key);v=stable(result)
            notice=str(result.get('output','')).startswith('Wasted call')and 'unchanged since' in str(result.get('output',''))
            if key not in self.history or not notice and self.history[key]!=v:identical=False
            if not notice:updates.append((key,v))
        self.history.update(updates);key=tuple(sorted(names))
        self.count=self.count+1 if identical and key and key==self.key else int(bool(key))
        self.key=key
        return self.count==3
def tests():
    def alarms(items):
        m=Monitor()
        return [j for j,x in enumerate(items) if m.observe(x)]
    r=('read_file',dict(path='a'),dict(output='value 42'))
    s=('read_file',dict(path='a'),dict(output='value 43'))
    t=('read_file',dict(path='b'),dict(output='value 42'))
    w=('edit',dict(path='a'),dict(output='done'))
    y=('read_file',dict(path='a'),dict(output='Wasted call — unchanged since the beginning'))
    assert alarms([[r],[y],[y]])==[2]
    assert alarms([[r],[r],[r],[r]])==[2]
    assert alarms([[r],[r],[s]])==[]
    assert alarms([[r],[r],[t]])==[]
    assert alarms([[r],[r],[w],[r],[r]])==[]
    assert alarms([[r],[r],[],[r]])==[]
    assert alarms([[r,t],[t,r],[r,t]])==[2]
    assert alarms([[r],[r,t],[r]])==[]
    assert alarms([[w],[w],[w]])==[]
    assert alarms([[r,r,r]])==[]
    return 10
def scan(v):
    e,=v['events'];calls=[x for x in e['trace'] if x['event']=='call']
    results={x['id']:x['value']for x in e['trace']if x['event']=='tool'}
    m=Monitor();j=0;flags=[];warnings=0;miss=0
    for i,t in enumerate(e['views']):
        n=len(t.get('actions',[]));block=calls[j:j+n];j+=n;items=[]
        if sorted(u['name']for u in block)!=sorted(t.get('actions',[])):
            return dict(skip=True,reason='Native tool wrapping changed the event names.')
        for x in block:
            if x['id']not in results:miss+=1;items=[];break
            z=results[x['id']]
            if 'unchanged since' in str(z)and 'Wasted call'in str(z):warnings+=1
            items.append((x['name'].split('__')[-1],x['args'],z))
        if m.observe(items) and i+1<len(e['views']):
            first=e['views'][i+1]['at']
            flags.append(dict(after=i+1,actions=[x[0]for x in items],first_s=first,remaining_wall=e['wall_s']-first,
              later_same_action=sum(t['name']==block[0]['name'] and t['args']==block[0]['args']for t in calls[j:])))
    if j!=len(calls):return dict(skip=True,reason='Missing native activity boundary')
    return dict(skip=False,flags=flags,unchanged_notices=warnings,missing_results=miss,terminal=e['stop'])
def run():
    a={tag:scan(v)for i in range(6)for tag,v in read(OUT/f'worker-{i}.json')['data'].items()if int(tag[:2])<90}
    assert len(a)==66
    b={t:scan(v)for t,v in read(OUT/'diagnosis/replays.json')['data'].items()if t[-1]in'SE'}
    save(OUT/'repetition.json',dict(controls=tests(),adaptive=a,replays=b,
       limits='Post hoc shadow observer. Detects three consecutive identical read batches on unchanged results. Changed data, tool arguments or intervening edits reset the streak. No response was interrupted. Does not detect equivalent searches under changed words. A flag establishes repetition only. It gives no evidence of a saved second or corrected answer. Native actions and observations are collected, with complex wrappers or unmapped boundaries reported as unscored.'))
    print('flags',[(k,v['flags'][0])for k,v in {**a,**b}.items() if v.get('flags')])
if __name__=='__main__':run()
