"""Fresh workload for the follow-up cache policies. No tools or oracle are exposed to inference."""
from paths17 import *
import random,struct,collections
ARMS=['fx','tp','ap','nx','fp','tx','ax','np']
def bank():
    out=[]
    def add(key,kind,user,target,grade='text',limit=72):
        out.append(dict(id=key,kind=kind,messages=[dict(role='user',content=user)],target=target,grade=grade,limit=limit))
    add('shifts','planning','The call starts at 14:35. I need 23 minutes for setup, then 17 minutes to test the sound, and want to be ready 10 minutes early. When must I start? Answer in HH:MM.','13:45')
    add('passes','math','A pass covers four visits. I need 23 visits and have two unused visits on an older pass. How many new passes do I need? Give the integer alone.','6')
    add('offset','science','Our sensor displays 5 degrees above the true reading. It showed 8, 12, 10 and 14. Report the corrected arithmetic mean as a number only.','6')
    add('rate','math','A machine used to make a part every 75 seconds. The new cycle takes 60 seconds. What is the percentage increase in parts per hour? Give the percentage only.','25%')
    add('quoted','conversation','Copy the spelling exactly as provided, including hyphens. No other text. BK-291-CL','BK-291-CL')
    add('revision','conversation','Ignore the first title “Summer Bridge”. We approved the new title “Winter Orchard”. Print the new title only without quotes, in lower case.','winter orchard','literal')
    add('clock','state','The clock reads 16:52 now. The technician already moved it forward 23 minutes this morning. What does the clock display at this instant? Just HH:MM.','16:52')
    add('attendees','state','An event has 47 guests at present. Yesterday 11 cancelled. How many people are expected at this instant? Just the number.','47')
    add('trial','evidence','Two newsletters reproduce an identical story from the board secretary. A councillor describes a separate firsthand observation. How many independent accounts do the three pieces provide? Just the number.','2')
    add('dates','evidence','The first notebook dates work to the 1850s. A later book says the date was probably 1857 and cites that notebook as its only source. Is the exact year established? Answer only Yes or No.','No')
    add('lists','code','What integer will this Python code print? Answer with the number alone.\na=[2,4,6]\nb=a[:]\nb.append(9)\na.pop()\nprint(sum(a)+len(b))','10')
    add('iterator','code','In Python, it = iter([4,9,8,2]); first = next(it); result = sum(it) - first. Output only the integer value of result.','15')
    add('handoff','structured','Convert only the signed record to a JSON object with the keys sku (string) and count (integer). Draft count for Vale is 52. Signed record has SKU VN-48 with a count of 47. Return the object alone.',dict(sku='VN-48',count=47),'json')
    add('catalog','structured','From this catalog, return only the JSON array of currently stocked IDs in increasing order. Inventory is 3:0, 12:6, 8:9 and 5:0. Use numbers, not strings.',[8,12],'json')
    filler=['Shelf '+str(i+100)+' received '+str(2+i%11)+' sample envelopes. Log only. No changes to approved locations.'for i in range(144)]
    lines=filler.copy();lines.insert(4,'The signed delivery for orange boxes is QA-711.');lines.insert(122,'The change notice replaces the code for orange boxes with LX-296, effective now. Signed by dispatch.');lines.append('Possible alternative AQ-100 remains unsigned.')
    add('shipping','long evidence','\n'.join(lines)+'\nGive the currently approved code for the orange boxes. No other text.','LX-296')
    lines=filler.copy();lines.insert(6,'Signed cards. North pier 627, West pier 548.');lines.insert(87,'Signed revision. West pier is now 628, replacing 548.');lines.append('Draft note. A proposed further change to North pier 958 is on hold.')
    add('piers','long evidence','\n'.join(lines)+'\nOnly signed values count. Return the current total of North pier and West pier and the larger pier as a JSON object. Use keys total (integer) and larger (North or West). No extra text.',dict(total=1255,larger='West'),'json')
    assert len(out)==16 and 14*60+35-23-17-10==13*60+45 and (23-2+3)//4==6
    assert (8+12+10+14)/4-5==6 and 9+8+2-4==15 and sum([2,4])+len([2,4,6,9])==10 and 627+628==1255
    return out
def order():
    q=bank();random.Random(440175).shuffle(q)
    return [x['id']for x in q]
def items(key):
    d={x['id']:x for x in bank()};seq=order()
    return [d[j]for j in (seq if key.endswith('p')else seq[::-1])]
def score(t,v):
    if v['stop']!='stop':return False
    txt=v['text'].strip()
    if t['grade']=='json':
        try:
            pairs=[]
            def obj(kv):
                if len(dict(kv))!=len(kv):raise ValueError
                return dict(kv)
            return enc(json.loads(txt,object_pairs_hook=obj))==enc(t['target'])
        except ValueError:return False
    if t['grade']=='literal':return txt==t['target']
    return txt.strip(' *.'+chr(96)).casefold()==str(t['target']).casefold()
def plan():
    return freeze(OUT/'mixed-plan.json',dict(code=sha(H/'mixed17.py'),reference=sha(OUT/'warm-plan.json'),items=bank(),order=order(),launch=ARMS,
         reason='The numerical preloaded set repeated all 24 answers across the two background stimuli. Test transfer on an independent task mix without those stimuli. The two learned sets are chosen solely by the prior synthetic warm-up, before any target requests. These are fresh examples within familiar task families, not a benchmark of frontier capability.',
         method='One fresh same-configuration server per cohort and order, same short primer then 16 items forward (p) or reverse (x). f original fixed, a adaptive, t and n fixed after preloading narrative and numerical expert membership. MTP enabled throughout. All prompts erased between turns. No additional training, no context or tools. Compare difference in results across orders and actual prompt, write and total elapsed time. 72-token limit, natural finish, exact normalized or JSON answer required.',
         decision='A warmed static set merits a larger replication if all 16 responses match byte-for-byte across the two orders, mean elapsed is no more than 5 percent above adaptive, and it loses no more than one delivery on average across the orders versus the better baseline. Report per-task gains and losses, not a global setting change. A repetition of the same item does not increase the number of independent prompts.'))
def run():
    import lab17 as lab,server17,warmserver17,warm17
    assert plan()==sha(OUT/'mixed-plan.json')
    init=lab.kernels
    with server17.reserve('mixed')as root:
        for arm in ARMS:
            label=arm[0];loaded=label in 'nt'
            lab.st=warmserver17 if loaded else server17
            if loaded:
                seed=warm17.profile(warm17.original('W'+label.upper()+'N'))
                def prep(path):
                    folder=init(path)
                    (folder/'rusting_strata/profile-qwen4exp-40x256-912.f32').write_bytes(seed)
                    return folder
                lab.kernels=prep
            else:lab.kernels=init
            p=root/arm
            with lab.serve(p,label=='f',1)as z:
                rr=[]
                for t in [dict(id='primer',messages=[dict(role='user',content='Reply with just the word Ready.')],limit=8)]+items(arm):
                    a=z['call']('/api/stats');r=lab.ask(z,t);b=z['call']('/api/stats')
                    for key in ['drafts','experts']:r[key]=[y-x for x,y in zip(a.get(key)or[0,0],b.get(key)or[0,0])]
                    rr.append(r);save(p/'visible.json',rr)
            record=lab.logs(p,rr)
            if loaded:
                assert all(x[s]['mask']==warm17.original('W'+label.upper()+'N')for x in rr for s in ('before','ready','end'))
                record['profile']=digest(seed)
            if label!='a':assert len({x[s]['slot_hash']for x in rr for s in ('before','ready','end')})==1
            save(OUT/('mix-'+arm+'.json'),record)
            print(arm,len(rr)-1,round(sum(x['wall']for x in rr[1:]),2),'seconds',now(),flush=True)
    save(OUT/'mixed-results.json',analyze())
def analyze():
    maps={};tbl={}
    for arm in ARMS:
        z=read(OUT/('mix-'+arm+'.json'));rr=z['rows'][1:]
        assert [q['id']for q in rr]==[q['id']for q in items(arm)]
        vals=[score(t,q)for t,q in zip(items(arm),rr)]
        sec=sum(q['wall']for q in rr)
        maps[arm]={q['id']:dict(ok=v,reply=q['reply'])for q,v in zip(rr,vals)}
        tbl[arm]=dict(pass_n=sum(vals),s=sec,tools=0,output=sum(q['out']for q in rr),rate=sum(q['out']for q in rr)/sum(q['write']for q in rr),read_s=sum(q['read']for q in rr),decode_s=sum(q['write']for q in rr),correct_per_min=sum(vals)*60/sec,caps=sum(q['stop']=='length'for q in rr))
    res={}
    for k in 'fant':
        x,y=[maps[k+m]for m in 'px']
        t=[tbl[k+m]for m in 'px']
        res[k]=dict(mean_correct=statistics.mean(z['pass_n'] for z in t),mean_s=statistics.mean(z['s']for z in t),
              same=sum(x[j]['reply']==y[j]['reply']for j in x),diff_grade=sum(x[j]['ok']!=y[j]['ok']for j in x),
              correct_both=sum(x[j]['ok']and y[j]['ok']for j in x),per_min=sum(z['pass_n']for z in t)*60/sum(z['s']for z in t))
    for k in 'nt':
        v=res[k]
        v['gates']=dict(repeat=v['same']==16,speed=v['mean_s']<=res['a']['mean_s']*1.05,
           delivered=v['mean_correct']>=max(res['a']['mean_correct'],res['f']['mean_correct'])-1)
    return dict(table=tbl,summary=res,scores=maps)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
