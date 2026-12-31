"""Dry controls for the reply option. No model or network needed."""
import sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import projects
import handoff as h
import handoff_cases as examples
import json


def test():
    def require(x):
        if not x:raise AssertionError('handoff diagnostic')
    cases=examples.cases()
    require(Counter((p['want'],p['position']) for p in cases)==
            {(m,i):n for m,n in [('retrieve',3),('direct',3),('ask',2)]for i in [0,1]})
    for family in {p['family']for p in cases}:
        pair=[p for p in cases if p['family']==family]
        require(len(pair)==2 and pair[0]['want']!=pair[1]['want'] and pair[0]['response']==pair[1]['response'])
    def tool(name,args):
        return dict(id='test',type='function',function=dict(name=name,arguments=args))
    for p,m in h.order(cases):
        valid=p['acceptable'][0] if p['want']!='ask' else ' or '.join(p['acceptable'])+'?'
        def fake(req):
            require(p['prompt']==req['messages'][1]['content'])
            reply=dict(content=valid)
            stop='stop'
            if len(req['messages'])==2:
                require(p['response'] not in str(req))
                if p['want']=='retrieve':
                    reply=dict(tool_calls=[tool('read_record',json.dumps({'id':p['record']}))])
                    stop='tool_calls'
            else:
                require(req['messages'][-1]['content']==p['response'] and req['max_tokens']==759)
            if m=='option' and stop=='stop':
                reply=dict(tool_calls=[tool('reply_now',dict(text=valid))])
                stop='tool_calls'
            return dict(finish_reason=stop,message=reply),dict(tokens=9)
        win=h.play(p,m,fake)
        require(win['metrics']['complete'])
        for msg in [
          dict(tool_calls=[tool('reply_now',dict(text=valid)),tool('read_record',{'id':p['record']})]),
          dict(tool_calls=[tool('reply_now','{"text":"x","text":"y"}')]),
          dict(tool_calls=[tool('reply_now',dict(text=valid,extra=0))]),
          dict(content='other',tool_calls=[tool('reply_now',dict(text=valid))]),
          dict(tool_calls=[tool('read_record',dict(id=p['record']+'-x'))]),
          dict(tool_calls=[tool('other',{})]),
        ]:
            require('invalid' in h.classify(p,m,msg,'tool_calls')[-1])
        body=dict(tool_calls=[tool('reply_now',dict(text=valid))])
        require(h.classify(p,m,body,'tool_calls')[1]==('submitted' if m=='option' else 'observe'))
        require(not h.score(p,[p['record'],p['record']],valid,'stop')['complete'])
        require(not h.score(p,win['actions'],valid,'length')['complete'])
    print('Eight paired settings and 48 paths verified, including rejection controls.')

if __name__=='__main__':test()
