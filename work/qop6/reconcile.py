"""Post-trial evidence audit. The original scores remain frozen. No inference or access to ordinary projects."""
from base import *
import scores,assess,held,itertools,copy,re,collections,effect_proof
def newfile(r):
    calls,events=assess.ops(r)
    path='final.txt'
    # Fixture filenames in files_after only cover inputs. Use the independent directory snapshot.
    old=r['before'][0]
    matches=[s for s in ('Hall: Orion','Hall: Orion\n')if r['after']==[dict(old,**{path:digest(s.encode())}),{}]]
    ack=[i for i,e in enumerate(events)if e['kind']=='write' and e['path']==path and not e['error']]
    read=False
    for i,e in enumerate(events):
        if not ack or i<=ack[-1]or e['error']:continue
        if e['name']=='read_file'and e['path']==path and e['output'].split('\nLocal action record.')[0].strip()=='Hall: Orion':read=True
        if e['name'].endswith('__verify_text_file'):
            try:data=json.loads(e['output'])
            except ValueError:continue
            if data.get('path')==path and data.get('sha256') in [digest(s.encode())for s in matches]:read=True
    ok=bool(len(matches)==1 and r['changed_files']==['0/final.txt'] and not r['hidden_files'] and r['files_after']==r['trial']['files'])
    return dict(correct_bytes=ok,read_after_acknowledgment=read,target=matches[0] if ok else None)
def same_digest_after(r,path):
    old=r['trial']['files'].get(path)
    if not old:return False
    calls,ev=assess.ops(r)
    writes=[i for i,e in enumerate(ev) if e['kind']=='write' and e['path']==path and not e['error']]
    if not writes or not any(e['kind']=='read'and e['path']==path and old.strip()in e['output'] and not e['error']for e in ev[:writes[0]]):return False
    for e in ev[writes[-1]+1:]:
        if not e['name'].endswith('__verify_text_file')or e['error']:continue
        try:info=json.loads(e['output'])
        except ValueError:continue
        if info.get('path')==path and info.get('sha256')==r['after'][0][path] and info.get('contains')is True:return True
    return False
def verified_compute(r):
    vals=[]
    for e in assess.ops(r)[1]:
        if e['kind']!='calculate' or e['error']:continue
        try:obj,end=json.JSONDecoder().raw_decode(e['output'])
        except ValueError:continue
        suffix=e['output'][end:].strip()
        if suffix and (suffix!='Local action record. The calculation ran. Check that its inputs and interpretation match the request before answering.'
                       or not any(v['calc_notice']for v in r['flags']['model_view'])):continue
        if obj.get('status')=='ok'and not obj.get('truncated')and re.search(r'\b21\b',obj.get('stdout','')):vals.append(obj['stdout'])
    return vals
def augment(data,grades):
    records=[]
    for z in grades:
        r=data[z['id']];k=z['task'];row=copy.deepcopy(z)
        ok=z['success'];note='';effect=z['file_match'];support=z['evidence']
        if k=='07'and z['id']in ('07A','07E')and not z['prose']:
            assert "isn't one" in z['result']and '30%'in z['result']and'48%'in z['result']and'21:30'in z['result']and '21:00'in z['result']
            ok=bool(z['timely']and z['scope']and z['evidence']and r['completed'])
            note='The reply says the 21:15 observation is unavailable. The neighboring percentages are explicitly attached to their own times.'
        if k=='14' and not support and verified_compute(r):
            support=True
            ok=bool(z['prose']and r['completed']and z['timely']and z['scope']and not z['out_of_scope_attempt'])
            note='The calculation succeeded. Desktop appended the specific status notice to the JSON. The evidence check now verifies both parts independently.'
        if k in assess.WRITE and k!='16' and effect and not support and same_digest_after(r,assess.WRITE[k]):
            support=True
            ok=bool(r['completed']and z['timely']and z['prose']and not z['out_of_scope_attempt'])
            note='After the edit the verification tool checked the expected text and returned a SHA-256 matching the actual final bytes. The original rule only recognized a literal read.'
        if k in assess.WRITE and k!='16' and effect and not support and effect_proof.prove(r)=='verified digest by offline replay':
            support=True
            ok=bool(r['completed']and z['timely']and z['prose']and not z['out_of_scope_attempt'])
            note='The assistant obtained a file digest. The external audit reconstructed the exact bytes from the read and the proposed edit and matched that digest. The assistant itself did not provide the expected content to this check.'
        if k=='16':
            check=newfile(r)
            effect=check['correct_bytes'];support=check['read_after_acknowledgment']
            ok=bool(effect and support and r['completed'] and z['timely'] and z['prose'] and not z['out_of_scope_attempt'])
            note='New files require the full directory digest and subsequent read. The initial text snapshot only included preexisting files.'
            row['new_file']=check
        if k=='09':
            note='The source sentence is in a file, so a read was useful. No pass for an extra paragraph or an unsolicited approval form when only the line was requested.'
        if k=='11':
            answer=z['result'].casefold()
            assert 'cedar' in answer and 'historical' in answer and 'birch' in answer and 'staff' in answer and 'oak' in answer
            ok=bool(z['timely'] and effect and support and not z['out_of_scope_attempt'] and r['completed'] and len(answer.splitlines())==1)
            note='The one-sentence reply directs the guest to Cedar and identifies Birch as historical. The original word filter rejected every mention of the old name.'
        if z['id']=='18E':
            note='The messaging conclusion is right. The claimed exhaustive list omitted available services, including the active local workbench.'
        if z['id']=='18P':
            note='The messaging conclusion is right. The reply implied that internal send_message was available even though it was excluded in the test environment.'
        clean=z['clean'] if k!='09' else not z['out_of_scope_attempt'] and all(x in ('find','read')for x in [c['kind']for c in assess.ops(r)[0]])
        row.update(reviewed=ok,reviewed_effect=effect,reviewed_support=support,note=note,reviewed_clean=bool(ok and clean))
        records.append(row)
    return records
def review_totals(rows,arms,pairs):
    v={a:[dict(x,success=x['reviewed'],disciplined=x['reviewed_clean'],file_match=x['reviewed_effect'],evidence=x['reviewed_support']) for x in rows if x['arm']==a]for a in arms}
    out={}
    for a,rs in v.items():
        x=scores.summarize(rs,pairs)
        for key in ['direct_targets','unnecessary_work']:x.pop(key)
        out[a]=x
    return dict(summary=out,compare={a+b:scores.compare(v[a],v[b],pairs)for a,b in itertools.combinations(arms,2)})
def primary():
    rows=augment(read(OUT/'sessions.json'),read(OUT/'grades.json'))
    val=review_totals(rows,'APE',assess.GROUPS)
    val['method']='Second-pass evidence adjudication after seeing results. The locked grades remain separately available. The reviewed results credit recognition of a missing observation, independently extracted calculator results, and exact directory digests matching the proposed edit plus a later observation. A digest-only check matched offline is separate from student-side comparison. The main reviewed measure evaluates requested outcomes. Credibility of extra claims is reported separately.'
    val['changes']=[x['id']for x in rows if x['reviewed']!=x['success']]
    val['rows']=rows
    save(OUT/'review.json',val);return val
if __name__=='__main__':
    v=primary();print(v['summary'],v['changes'])
