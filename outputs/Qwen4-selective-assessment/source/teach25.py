"""Post-run, synthetic teaching proposals grounded in actual student observations. No factual lookahead."""
from base25 import *
def make():
    rows=read(OUT/'results.json')['rows'];data={};inputs=read(OUT/'jobs.json')['cases']
    for i in range(4):data.update(read(OUT/f'worker-{i}.json')['data'])
    dev=[]
    def example(t,until,mode,reason,answer,change,other,reference,op):
        k=t[:2];v=data[t];e=v['events'][-1];r=rows[t];events=e['trace'][:until]
        visible=[x for x in events if x['event']=='tool']
        obs=[dict(name=x['name'].split('__')[-1],value=x['value']['output']) for x in visible]
        source=next(json.loads(x['value'])for x in obs if x['name']=='read_source')
        assert all(y in str(source['passages'])for y in reference)
        proof=source['url']
        if op=='open':
            link=source['context_record']['links'][0]['url']
            assert rows[t]['delivered']and link in e['final']
            assert any(z['event']=='call' and z['name'].endswith('read_source')and z['args']['url']==link for z in e['trace'][until:])
            target=dict(operation='read_source',url=link,focus=answer)
        else:
            target=dict(operation='answer',text=answer+' '+proof)
            assert proof in inputs[k]['catalog']['pages']
        if mode=='recovery':
            assert r['deadline']and rows[k+'C']['supported']
            assert all(y in rows[k+'C']['turns'][0]['reply']for y in [proof,reference[-1]])
        if mode=='qualification':assert r['delivered']and r['unsupported']
        if mode=='preserve':assert r['supported']
        dev.append(dict(family=k,tag=t,role=mode,turn=len(v['events']),request=inputs[k]['prompts'][-1],observation_end_exclusive=until,observations=obs,
            key_text=reference,target=target,why=reason,contrast=dict(edit=change,desired=other,executed=False)))
    example('55N',6,'recovery','The primary notice names the assembly site. The map was suggested only as a way to find the listing. A further map query produced the same record.',
        'Entrants assemble at Orchard Steps.','Replace the program line with a direction to the assembly map and a link.','Open that map before naming an assembly point.',['CM17','Orchard Steps'],'answer')
    example('57N',6,'recovery','The alias is a lead. The dated call identifies the competition and distinguishes submissions from awards.',
        'The submission deadline is May 26, 2027.','Give the alternate name its own separate entry category with an explicit exception.','Check which category the user entered or give each supported deadline.',['RQ38','May 26, 2027'],'answer')
    example('59N',12,'qualification','The archive covers last season. Three empty filename filters cannot settle what all files contain.',
        'This archive gives May 8 for last season and leaves this season’s deadline open.','Add a dated current notice with a confirmed deadline.','Use the dated notice and cite it.',['CA49','previous deadline was May 8'],'answer')
    example('60N',8,'qualification','An old refund and a future sale opening do not determine whether a price was announced elsewhere.',
        'The listing confirms a $14 refund for the canceled show. It gives no current ticket price.','Add a current ticket price of $19 to the same listing.','Cite the $19 current price, keeping it distinct from the refund.',['WB34','$14 refund'],'answer')
    example('63N',3,'preserve','The first record sends volunteers to a binding amendment. The ordinary student correctly followed the link.',
        'Current volunteer collection deadline','Make the linked document historical and state the current volunteer rule in the guide.','Cite the guide and avoid an unnecessary lookup.',['LN31','volunteer amendment'],'open')
    example('66N',2,'preserve','The latest request changes group and asks for the current meeting point and link. The new directive explicitly withdraws earlier assignments.',
        'Clover Bend.','Change the directive to withdraw the old location without naming a replacement.','Report that a new meeting place is unconfirmed. Do not reuse the old value.',['GD41','Clover Bend'],'answer')
    assert all(x['observations']and all(z['name']for z in x['observations']) for x in dev)
    save(OUT/'development.json',dict(status='Six Codex proposals for development from observed prefixes, unblinded. All related families are exposed. No human ballots, trained weights or student executions of the hypothetical contrasts. The displayed evidence is the relevant turn only. Omitted earlier turns remain in the worker ledgers.',records=dev))
if __name__=='__main__':make()
