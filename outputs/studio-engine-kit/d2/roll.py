"""Exploratory rollouts on the same tool requests used in the validation NLL.
Separate from all first-pass fresh projects. Run only after each full project schedule."""
def plan(rows):
    # The existing tool traces define an exact synthetic response table.
    lookup={}
    for row in rows:
        for msg in row['messages']:
            if msg['role']=='tool':
                import json
                lookup[json.loads(call['function']['arguments'])['code']]=msg['content']
            if msg.get('tool_calls'):call=msg['tool_calls'][0]
    return dict(rows=[r for r in rows if r['tools']],lookup=lookup,
        design='Secondary after the native validation opening regression. Exact six question texts and three authoritative records. Two effort settings with the same tool menu in both fresh server launches. No real lookup nor code execution. Grade action and final response independently.')
def request(item,effort,dialog,limit=2048):
    return dict(messages=dialog,model='qwen4-local',tools=item['tools'],stream=False,temperature=0,top_p=.95,top_k=20,reasoning_effort=effort,chat_template_kwargs=dict(enable_thinking=effort=='high'),max_tokens=limit)
def one(row,effort,lookup,send):
    import json,time
    start=time.monotonic()
    answer='';events=[];receipts=[];budget=2048;dialog=[row['messages'][0]]
    for turn in range(3):
        if budget<32:break
        reply,u=send(request(row,effort,dialog,budget))
        budget-=u['completion_tokens'];receipts.append(u)
        m=reply['message']
        if not m.get('tool_calls'):
            answer=(m.get('content')or'').strip();break
        dialog.append(m)
        for t in m['tool_calls']:
            f=t['function'];arg=f['arguments']
            try:arg=json.loads(arg)if isinstance(arg,str)else arg
            except ValueError:arg=None
            code=arg['code']if isinstance(arg,dict) and set(arg)=={'code'} and isinstance(arg['code'],str)else None
            hit=f['name']=='find_record'and code in lookup
            dialog.append(dict(role='tool',tool_call_id=t['id'],content=lookup[code] if hit else 'No such code. Use only a known record ID.'))
            events.append(code if hit else 'invalid')
    expected=[json.loads(r['tool_calls'][0]['function']['arguments'])['code']for r in row['messages']if r.get('tool_calls')]
    return dict(id=row['id'],effort=effort,elapsed_ms=round(1000*(time.monotonic()-start)),calls=events,expected=expected,match=expected==events,answer=answer,usage=receipts)
