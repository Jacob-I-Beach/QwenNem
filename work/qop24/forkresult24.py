from base24 import *
def run():
    f=read(OUT/'forks/data.json');p=read(OUT/'forks/design-v2.json')
    z=[]
    for t in p['order']:
        e=f['data'][t]['events'][0];k=t[:2]
        assert e['stop']=='end_turn' and not e['changed']
        x=next(v['fork']for v in e['views']if 'fork'in v)
        items=[]
        for act in x['answers']:
            c=e['calls'][act['call_index']]
            result='Tool request' if act['proposed']else'Defer'if act['reply'].strip().startswith('CONTINUE')else 'Answer'if act['reply'].strip()else'Empty'
            items.append(dict(act, result=result,cached=c['engine']['cached_tokens'],prompt=c['engine']['prompt_tokens'],seconds=round(c['end_s']-c['start_s'],4)))
        a,b=items[0],items[-1]
        assert a['request']==b['request']
        z.append(dict(key=k,actions=items,before_after_agree=a['result']==b['result'],same_reply=a['reply']==b['reply'],same_cache=a['cached']==b['cached']))
        print(k,[(x['condition'],x['result'],x['cached'])for x in items])
    save(OUT/'forks/decisions.json',z)
if __name__=='__main__':run()
