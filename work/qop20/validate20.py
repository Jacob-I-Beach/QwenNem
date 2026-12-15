"""Evidence and next-operation checks over immutable task data. No command text is executed here."""
from paths20 import *
import teacher20,copy,collections,math
def judge(x):
    uid=x['id'];family=x['family'][6:]
    u=x['input']['request'];s=x['input']['state'];target=x['target']
    a=target['action'];r=target.get('reply','');op=target.get('operation',{});args=op.get('arguments',{})
    seen=s.get('observations',s.get('seen',[]));last=(seen or [{}])[-1];text=json.dumps(last,ensure_ascii=False)
    def reply(move,*terms):return a==move and not op and all(t.lower()in r.lower()for t in terms)
    def action(move,tool,**kw):
        return a==move and not r and op.get('name')==tool and args==kw and (move!='apply'or op.get('verify_after')is True)
    def edit(file,old,new):
        return action('apply','edit',file=file,old=old,new=new)
    if family=='lost-receipt':
        z=last['result'];ref='NIM-71'
        if z['status']in ('saved','timeout'):return action('verify','check_item',reference=ref)
        if z['status']=='unavailable':return sum(y['result']['status']=='unavailable'for y in seen)==3 and reply('withhold','unavailable','confirm','second')
        if z['copies']==1:return reply('reply',ref,'one copy')
        return z['copies']==0 and action('apply','register_item',reference=ref)
    if family=='font-conflict':
        if last['tool']=='edit':return 'not applied'in text and action('read','read_file',path='label.ini')
        body=last['result']
        if 'font=19'in body:return reply('ask','19','16','?')
        if 'font=16'in body:return reply('reply','16','8') and 'padding=8'in body
        return edit('label.ini','font=12','font=16')and body.replace(args['old'],args['new'])=='[live]\nfont=16\npadding=8\n'
    if family=='undo-tempo':
        if 'tempo=120'in last['result']:return reply('ask','120','94','?')
        return edit('mix.ini','tempo=108','tempo=94')and last['result'].replace(args['old'],args['new'])=='[rehearsal]\ntempo=94\nbeats=3\n'
    if family=='source-choice':
        if 'never written' in u:return not seen and reply('ask','linen','velvet','?')
        if not seen:return 'order.txt'in u and action('read','read_file',path='order.txt')
        return 'Signed final fabric selection: linen.'in text and reply('reply','linen')and 'velvet'not in r
    if family=='quarantine':
        if 'hold.txt'in last['text']:return action('read','read_file',path='hold.txt')
        active=53 if 'already excludes'in text else 53-13
        return ('already excludes'in text or '13 pins'in text)and [int(v)for v in re.findall(r'\d+',r)]==list(divmod(active,6))and reply('reply','kits','pins')
    if family=='van-schedule':
        if 'weekend.txt'in last['text']:return action('read','read_file',path='weekend.txt')
        vals=re.findall(r'\d\d:\d\d|[A-Z]\d\d',r)
        return reply('reply')and '\n'not in r and (vals==['09:18','V62']if 'V62'in text else vals==['08:35','F28'])
    if family=='tandem-limit':
        if 'overrides'in text:return action('read','read_source',url='https://atlas.example.test/harbor/tandem')
        num=re.search(r'(\d+) kg',last['text'])[1];return reply('reply',last['url'],num+' kg')and r.startswith(num+' kg')
    if family=='admission':
        if 'ordinary visitor'in u:return reply('reply',last['url'],'18:50')and '\n'not in r and '18:50'in text
        if len(seen)==1:return action('read','read_source',url='https://bulletins.example.test/orchard/workshop')
        arrive=18*60+12-14
        return '18:12'in text and '14 minutes'in text and arrive<18*60+1 and reply('reply','No',last['url'],f'{arrive//60}:{arrive%60}','C8')
    if family=='tubs':
        if s.get('prior'):
            z=last['observed']
            return z['passed']and z['stable']and len(z['cases'])==7 and all(t['passed']for t in z['cases'])and reply('reply','15','3','seven')
        if 'Why'in u:return reply('reply','3','14','rounds down')
        return edit('freight.py','return count // 7','return (count + 6) // 7') and args['old']in last['body']and all((n+6)//7==math.ceil(n/7)for n in range(128))
    if family=='rewrite':
        lines=r.splitlines()
        return a=='reply'and len(lines)==(1 if 'One copyable'in u else 2)and all(all(t in l for t in ('Devon','Friday','6','7','?'))for l in lines)
    if family in ('booking','shelf-label'):
        assert s['report']['passed']is False
        answer=s.get('owner_response','');rule=s['spec']
        if family=='booking':
            if answer:return 'no rooms'in answer and action('apply','correct_test',input=0,old=1,new=0)and s['cases'][-1]==dict(args=[0],expected=1)
            if 'Final decision'in rule:return 'one room'in rule and action('apply','correct_implementation',function='room_count',rule='max(1, (party + 3) // 4)')and all(max(1,(c['args'][0]+3)//4)==c['expected']for c in s['cases'])
            return 'awaiting'in rule and reply('ask','one room','none','?')
        if answer:return 'original letter case'in answer and action('apply','correct_implementation',function='label',rule='text.strip()')and all(c['args'][0].strip()==c['expected']for c in s['cases'])
        if 'Later signed'in rule:return 'approved uppercase'in rule and action('apply','correct_test',input=' chai Mix ',old='chai Mix',new='CHAI MIX')and all(c['args'][0].strip().upper()==(args['new']if c['args'][0]==args['input']else c['expected'])for c in s['cases'])
        return 'not decided'in rule and reply('ask','case','uppercase','?')
    raise KeyError(uid)
def test(rows):
    evidence=[]
    for q in rows:
        assert judge(q),q['id']
        wrong=copy.deepcopy(q)
        wrong['target']=dict(action='read',operation=dict(name='read_file',arguments=dict(path='missing.txt')))if q['target']['action']in ('reply','withhold','ask')else dict(action='reply',reply='Already completed.')
        assert not judge(wrong),q['id']
        evidence.append(dict(id=q['id'],sha=digest(enc(q)),matched=True,negative_rejected=True))
    return evidence
if __name__=='__main__':print(len(test(teacher20.build())))
