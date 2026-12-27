"""Align future request fixtures and exact variants with a live-style serialization."""
import hashlib,json,subprocess
import orders,roll
def dataset(wire,course):
    for q in wire[20:]:
        yield dict(messages=q['messages'],tools=q['tools'],reasoning_effort='none',chat_template_kwargs=dict(enable_thinking=False))
    for row in course['rows']:
        for j in row['assistant_targets']:
            assert row['messages'][j]['role']=='assistant'
            yield roll.request(row,'none',row['messages'][:j])
def packet(plan,course):
    return [json.dumps(q,ensure_ascii=False).encode() for q in dataset(orders.jobs(plan),course)]
def sha(x):return hashlib.sha256(x).hexdigest()
def check(pack,plan,course,wire,prefix):
    qs=packet(plan,course)
    assert len(qs)==178==len(pack['rows'])
    for q,v in zip(qs,pack['rows'],strict=True):
        assert sha(q)==v['request']
    for key in ('reader','release'):
        assert pack['render'][key]['exe']==prefix['programs'][key]['binary']
    assert pack['render']['reader']['sha']==pack['render']['release']['sha']
    for r,v in zip(wire['raw']['original'][20:],pack['rows'][:144],strict=True):
        assert orders.digest(r['tokens'])==v['ids']and len(r['tokens'])==v['count']
    return True
if __name__=='__main__':
    from local import read,ROOT,RIG,model_files,KIT,write
    qs=packet(read(KIT/'plan.json'),read(KIT/'lessons.json'))
    order=b'\n'.join(qs)+b'\n'
    render={}
    for key in ('reader','release'):
        tool=ROOT/('cpu-'+key+'.exe')
        proc=subprocess.run([str(tool),str(RIG/'models'/model_files[0])],input=order,stdout=subprocess.PIPE,check=True)
        render[key]=dict(exe=sha(tool.read_bytes()),sha=sha(proc.stdout))
    assert render['reader']['sha']==render['release']['sha']
    rows=[]
    for b,line in zip(qs,proc.stdout.splitlines(),strict=True):
        ids=json.loads(line)['tokens']
        rows.append(dict(request=sha(b),ids=orders.digest(ids),count=len(ids)))
    print('Both CPU builds matched',len(rows))
    write(KIT/'parity.json',dict(render=render,rows=rows))
