from base9 import *
def collect():
    res={}
    for folder in ('reproductions','timed','channel','retrace'):
        tests={}
        for p in sorted((H/folder).glob('*.json')):
            v=read(p)['events'][0];o=v['channel']
            tests[p.stem]=dict(stop=v['stop'],seconds=v['wall_s'],complete=o['completed'],messages=o['counts'],bad=o['bad_lines'],disconnected=o['lost'],
                written_before_cancel=any(t['sub']=='turn_result'for t in o['before_cancel']),stored=any(t['sub']=='turn_result'for t in o['after']),
                last_display_event=o.get('text',[{}])[-1].get('last'),answer_hash=digest(v['final'].strip().encode()),
                permissions=o['permissions'],n_tool_calls=sum(w['event']=='call' for w in v['trace']))
        if tests:res[folder]=tests
    return res
if __name__=='__main__':
    res=collect()
    for group,tests in res.items():
        for k,t in tests.items():
            print(group,k,t['stop'],t['written_before_cancel'],t['stored'],t['disconnected'],t['messages'].get('session_update/agent_thought_chunk'),t['messages'].get('client_evicted'))
    save(OUT/'channel-checks.json',res)
