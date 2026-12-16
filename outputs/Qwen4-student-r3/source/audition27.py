"""Teacher audition with the same deterministic functions. The key and transient reasoning remain in memory only."""
from course27 import *
import concurrent.futures
import hosted27 as api
from threading import Lock
providers=['deepseek-v4-pro','deepseek-flash']
lock=Lock()
class Budget:
    def __init__(self):self.path=H/'audition'/'allowance.json';self.rows=read(self.path)if self.path.exists()else[]
    def book(self,tag,q):
        # Bound inputs by conservative byte counts, add 1200 for framing, use peak cache-miss price.
        a=len(enc(q))+1200
        cost=(a*1.32+q['max_tokens']*3.96)/1e6
        with lock:
            if sum(t['reserved']for t in self.rows)+cost>4.90:raise RuntimeError('Budget reached')
            self.rows.append(dict(id=tag,reserved=cost,input_bound=a));save(self.path,self.rows)
        return a
def play(card,model,send):
    obs=full_prompt(card);log=[];calls=[];reply='';op='';query='';outcome='invalid'
    for i in range(2):
        q=dict(model=model,messages=obs,tools=card['tools'],max_tokens=2048,thinking=dict(type='enabled'),reasoning_effort='high')
        r=send(card['id']+'/'+model+'/'+str(i),q)
        a=r['choices'][0];msg=a['message'];us=r.get('usage',{});end=a.get('finish_reason')
        log.append(dict(model=r.get('model'),finish=end,prompt=us.get('prompt_tokens',0),output=us.get('completion_tokens',0),
            cached=us.get('prompt_cache_hit_tokens',0),emitted_characters=len(msg.get('reasoning_content')or'')))
        tools0=msg.get('tool_calls')or[]
        if i==0:
            if len(tools0)!=1 or end!='tool_calls':outcome='missing or multiple calls';break
            x=tools0[0];op=x['function']['name'];raw=x['function']['arguments']
            try:
                args=json.loads(raw)if type(raw)==str else raw
                data=call(card,op,args);query=args['query']
            except (ValueError,KeyError,AssertionError,TypeError):
                outcome='invalid call';break
            # Carry the provider-required assistant fields back only for its own continuation.
            part={k:v for k,v in msg.items()if k in ['role','content','tool_calls','reasoning_content']}
            obs.extend([part,dict(role='tool',tool_call_id=x['id'],content=data)])
        else:
            if tools0 or end!='stop':outcome='unfinished';break
            reply=msg.get('content')or''
            outcome='accepted'if candidate(card,op,query,reply)else 'wrong source or answer'
    return dict(id=card['id'],requests=log,source=op,query=query,reply=reply,reason=outcome,accepted=outcome=='accepted')
def hosted():
    assert __debug__
    plan()
    policy=freeze(OUT/'audition-plan.json',dict(task=sha(OUT/'teaching-tasks.json'),providers=providers,runner=sha(H/'audition27.py'),budget_usd=5,
        scope='Only the 64 synthetic prompts and tool data in the teaching plan. Two responses per teacher at most. Keep visible answers and calls for local validation. No benchmark keys, personal files, credentials or private chats sent.'))
    k=api.key();budget=Budget()
    assert sorted(set(providers)-set(v['id']for v in api.send(k,'/models')['data']))==[]
    initial=api.balance(k)['USD']
    assert initial>0
    def send(tag,q):
        b=budget.book(tag,q)
        r=api.send(k,'/chat/completions',q)
        assert r['usage']['prompt_tokens']<=b and r['usage']['completion_tokens']<=q['max_tokens']
        return r
    dest=H/'audition';dest.mkdir(exist_ok=True)
    items=records()
    def one(pair):
        model,key=pair
        p=dest/model/(key+'.json')
        if p.exists():return read(p)['accepted']
        try:
            result=play(items[key],model,send)
        except Exception as e:
            raise RuntimeError('Provider trial failed '+model+' '+key+' '+(str(e)[:45]if type(e)is RuntimeError else type(e).__name__))from None
        save(p,result);return result['accepted']
    try:
        for model in providers:
            result=one((model,'t000'));print('One task',model,result,flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
            hits=0
            for i,ok in enumerate(pool.map(one,[(m,key)for key in items for m in providers]),1):
                hits+=int(ok)
                if i%16==0:print(i,'reviewed',hits,'verified',now(),flush=True)
    finally:
        end=api.balance(k)['USD']
        path=dest/'cost.json'
        runs=read(path)if path.exists()else[]
        runs.append(dict(observed_change=round(initial-end,7),ceiling_reserved=sum(r['reserved']for r in budget.rows),requests=len(budget.rows)))
        save(path,runs)
        print('Observed USD change',runs[-1]['observed_change'],'bounded',round(runs[-1]['ceiling_reserved'],3),flush=True)
if __name__=='__main__':hosted()
