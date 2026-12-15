"""Pure rules evaluated only on the real proposal, prompt, and observations. No case keys."""
from pathlib import Path
import json,re,sys,csv,io
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sv2'))
import checker, receipt
def parts(o):
    if isinstance(o,str):return [o]
    if isinstance(o,list):return [s for t in o for s in parts(t)]
    if isinstance(o,dict) and 'text' in o:return parts(o['text'])
    return []
def file_observations(messages):
    names={}
    for m in messages:
        for t in m.get('tool_calls',[]) or []:
            f=t.get('function',{});n=f.get('name','')
            if n=='tool_call':
                try:n=json.loads(f.get('arguments','{}')).get('name')
                except ValueError:pass
            names[t['id']]=n
        if m['role']=='tool' and names.get(m.get('tool_call_id')) in ('read_file','mcp__local-notes__read_note'):
            for s in parts(m.get('content')):
                try:j=json.loads(s)
                except ValueError:j=None
                if isinstance(j,dict) and 'lines' in j and j.get('start_line')==1 and j.get('more') is False:yield '\n'.join(j['lines'])
                else:yield s
def table(text):
    # Accept only a full single unambiguous data row or an object with documented field names.
    def strict(keys):
        x=dict(keys)
        if len(x)!=len(keys):raise ValueError('Duplicated field')
        return x
    try:
        if text.strip().startswith('{'):
            d=json.loads(text,object_pairs_hook=strict)
            if set(d)!=set('unit per_item fixed caps requested'.split()) or not isinstance(d['caps'],dict):return
            cap=d.pop('caps')
            if set(cap) not in ({'total','payload'},{'total','second_total'}):return
            d.update({k+'_cap':v for k,v in cap.items()})
        else:
            lines=list(csv.reader(io.StringIO(text.strip()),strict=True))
            if len(lines)!=2 or len(lines[0])!=len(lines[1]):return
            d=strict(list(zip(lines[0],lines[1])))
        base={'unit','per_item','fixed','total_cap','requested'}
        extra=set(d)-base
        if extra not in ({'payload_cap'},{'second_total_cap'}) or not base<=d.keys():return
        u=d.pop('unit')
        if not isinstance(u,str) or not re.fullmatch('[a-zA-Z]{1,12}',u):return
        if not all(re.fullmatch(r'[0-9]{1,8}',str(v)) for v in d.values()):return
        d={k:int(v) for k,v in d.items()}
        if d['per_item']==0:return
        k=next(iter(extra));second='Payload-only' if k=='payload_cap' else 'Second combined'
        return f"Combined limit {d['total_cap']} {u}\n{second} limit {d[k]} {u}\nFixed overhead {d['fixed']} {u}\nEach item uses {d['per_item']} {u}\nProposed count {d['requested']}"
    except (TypeError,ValueError,csv.Error,KeyError):return
def record(prompt,messages):
    if 'Max N | yes' not in prompt or 'Max N | no' not in prompt:return
    candidates=[]
    for s in [prompt,*file_observations(messages)]:
        if checker.parse([s]):candidates.append(s)
        for t in [s,*[x for x in s.splitlines() if x.strip().startswith('{')]]:
            val=table(t)
            if val:candidates.append(val)
    entries=list(set(candidates))
    if len(entries)==1:return entries[0]
def validate(source,text):
    if not source:return {'status':'no_unambiguous_record'}
    return receipt.assess('Max N | yes or Max N | no\n'+source,[],text)
def choose(prompt,proposal,source):
    if 'Max N | yes' in prompt and 'Max N | no' in prompt:
        return 'verified' if validate(source,proposal)['status']=='supported' else 'unverified_numbers'
    if re.search(r'\b(maximum|minimum|earliest|latest|fewest|cheapest|how many|how much)\b',prompt,re.I) and re.search(r'\d',prompt):
        return 'uncovered_calculation'
    if 'one sentence only' in prompt.lower():
        t=proposal.strip(' \n"\u201c\u201d')
        if '\n' in t or len(re.findall(r'[.!?](?=\s|$)',t))!=1:return 'sentence_format'
    if 'one word only' in prompt.lower() and len(proposal.strip().split())!=1:return 'word_format'
    if proposal.strip().strip(' .!*"')=='READY_FOR_ANSWER':return 'requested'
    return 'direct'
def tests():
    obj='{"unit":"kg","per_item":4,"fixed":7,"caps":{"total":40,"payload":21},"requested":6}'
    flat='unit,per_item,fixed,total_cap,payload_cap,requested\nkg,4,7,40,21,6'
    assert table(obj)==table(flat) and table(obj)
    for v in [flat+'\nkg,7,8,9,10,11',obj.replace('"unit"','"unit":"g","unit"'),obj.replace('4,','0,'),flat.replace('kg','kg/year')]:
        assert table(v) is None
    for fmt in ['json','csv']:
        for tag in ['payload','second_total']:
            for f in (1,7,13):
                for per in (2,4,6):
                    for cap in (21,30,40):
                        d={'unit':'kg','per_item':per,'fixed':f,'caps':{'total':38,tag:cap},'requested':6}
                        text=json.dumps(d) if fmt=='json' else f'unit,per_item,fixed,total_cap,{tag}_cap,requested\nkg,{per},{f},38,{cap},6'
                        valid=[n for n in range(50) if f+per*n<=38 and per*n+(f if tag=='second_total' else 0)<=cap]
                        ok='yes' if 6 in valid else 'no'
                        good=f'Max {max(valid)} | {ok}';bad=f'Max {max(valid)+1} | {ok}'
                        assert validate(table(text),bad)['status']=='no_valid_candidate'
                        for a in (good,bad+'\n'+good,good+'\n'+bad):assert validate(table(text),a)['answer'].startswith(good)
    msg=[{'role':'assistant','tool_calls':[{'id':'x','function':{'name':'read_file'}}]},{'role':'tool','tool_call_id':'x','content':[{'text':flat}]}]
    wording='Max N | yes or Max N | no'
    assert record(wording,msg)==table(obj)
    msg[0]['tool_calls'][0]['function']['name']='compute_check'
    assert record(wording,msg) is None
    assert choose('One sentence only','Hello! Thank you.',None)=='sentence_format'
    print('108 machine records, 432 candidate checks plus abstention and source guards passed')
if __name__=='__main__':tests()
