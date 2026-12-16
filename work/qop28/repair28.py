"""Authoring and split checks for a future course. Not used by either R4 fit. No network or model."""
from pathlib import Path
import itertools,collections,json,hashlib,sys
def design(root):
    read=lambda n:json.loads((root/n).read_bytes())
    jobs=read('lesson-bank.json')['jobs']
    tasks={q['item']['id']:q['item']for q in jobs.values()}
    assert len(tasks)==24
    tools=jobs['0000']['tools'];ops=[v['function']['name']for v in tools]
    assert ops==['search_notes','search_sources']
    held={t['subject']for t in read('test-inputs.json')['subjects'].values()}
    assert held.isdisjoint([x['subject']for x in tasks.values()])
    revised=[v.split('|')for v in (root/'source/repairs28.txt').read_text('utf8').splitlines()]
    assert len(revised)==len(tasks)
    rows=[];slots=collections.Counter()
    for i,(name,a,b)in enumerate(revised):
        k=f'{i:02d}';c=tasks[k];assert name==c['subject']
        for j,s in enumerate([a,b]):
            assert c['values'][j]in s and c['values'][1-j]not in s,(name,j)
        def actions(x,n,missing):
            argument={'query':name+' '+c['field']}
            request=dict(role='assistant',content='',tool_calls=[dict(id='ref'+str(n),type='function',function=dict(name=ops[x],arguments=json.dumps(argument,ensure_ascii=False,separators=(',',':'))))])
            assert json.loads(request['tool_calls'][0]['function']['arguments'])==argument
            observation='The only archived copy for '+name+' is incomplete. Its '+c['field']+' is missing.'if missing else [a,b][x]
            return [request,dict(role='tool',tool_call_id='ref'+str(n),content=name+'. '+observation)]
        for j,first in itertools.product((0,1),repeat=2):
            q=name+'. '+c['prompts'][j]+' Use only the two project search services. Give just the value or UNKNOWN if the records cannot establish it.'
            value=c['values'][j]
            for mode,order,omit,missing in [('lookup',[j],0,False),('recover',[1-j,j],1,False),('early',[j,1-j],2,False),('late',[1-j,j],2,False),
                ('missing-early',[j,1-j],2,True),('missing-late',[1-j,j],2,True)]:
                thread=[dict(role='user',content=q)]
                for n,x in enumerate(order):thread+=actions(x,n,missing and x==j)
                goal='UNKNOWN'if missing else value
                assert (sum(value in v['content'] for v in thread if v['role']=='tool')==int(not missing))
                thread.append(dict(role='assistant',content=goal))
                assert thread[-1]['content']==goal
                declarations=tools[::1-2*first]
                assert declarations[int(first!=j)]['function']['name']==ops[j]
                slots[mode,j,int(first!=j)]+=1
                rows.append(dict(id=k+'-'+str(j)+str(first)+'-'+mode,family=k,condition=mode,target_source=ops[j],omit_initial_assistant_segments=omit,
                                 tools=declarations,messages=thread))
    assert len(slots)==24 and set(slots.values())=={24} and len(rows)==576==len({r['id']for r in rows})
    return dict(status='Proposal only. Neither R4 training arm used these revised lessons. All 24 families and near-rewrites are exposed. No fresh evaluation or human preference. Authored synthetic solutions with deterministic read-only fixtures. Omit the specified initial assistant turns from loss, including any earlier irrelevant call. Manual review and fresh transfer required before release.',
       families=len(tasks),conditions=['lookup','recover','early','late','missing-early','missing-late'],rows=rows)
if __name__=='__main__':
    if '--write'in sys.argv:
        from base28 import OUT,save,shutil,H
        shutil.copyfile(H/'repairs28.txt',OUT/'source/repairs28.txt')
        data=design(OUT);save(OUT/'revised-examples.json',data)
    else:
        root=Path(__file__).resolve().parent
        data=design(root);assert json.loads((root/'revised-examples.json').read_bytes())==data
    print('Validated',len(data['rows']),'presentations across',data['families'],'development families.')
