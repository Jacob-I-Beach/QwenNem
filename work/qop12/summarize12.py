from base12 import *
import statistics,collections,math
def tabulate(config,rows):
    result={}
    for mode in config:
        subset={r['tag']:r for r in rows if r['variant']==mode}
        def series(label):return [x for k,x in subset.items()if k.startswith(label)]
        def med(v,attr):
            values=[x[attr]for x in v if x.get(attr)is not None]
            return round(statistics.median(values),5)if values else None
        tmp={}
        for label in ('one4096','one32768','cold4096','warm4096','cold32768','warm32768','cold131072','warm131072','generate'):
            subset2=series(label)
            if not subset2:continue
            flags=[t['bridge']if label.startswith('warm') else t['recall'] if label.startswith('cold') else t.get('sequence')for t in subset2]
            tmp[label]=dict(count=len(subset2),**{field:med(subset2,field)for field in ('input_count','output_count','cache','input_rate','output_rate','wall','prefill_s','decode_s','first_text','expert_resident_pct')},
                 verified=sum(bool(v)for v in flags)if all(x is not None for x in flags)else None,
                 hashes=list(dict.fromkeys(v['reply_sha']for v in subset2)))
        result[mode]=tmp
    pairs=[]
    for reference,option in [('matched','wide'),('matched','floating'),('matched','trace'),('matched','small'),('adaptive','matched'),('matched','stages'),('wide','adaptive-wide')]:
        a,b=result.get(reference,{}),result.get(option,{})
        for k in a:
            if k not in b or k.startswith('warm'):continue
            metric='output_rate'if k.startswith('generate')else'input_rate'
            if not a[k][metric]or not b[k][metric]:continue
            matched=bool(config[reference]['slots']==config[option]['slots']and config[reference]['fixed']and config[option]['fixed'])
            pairs.append(dict(control=reference,alternative=option,request=k,metric=metric,matched_slots=matched,
               throughput_change_pct=round(100*(b[k][metric]/a[k][metric]-1),2),
               seconds_saved=round(a[k]['wall']-b[k]['wall'],4),same_reply_set=sorted(a[k]['hashes'])==sorted(b[k]['hashes'])))
    return dict(variants=result,pairs=pairs)
def logs(folder):
    ls=[]
    for name in ['stderr.log','stdout.log']:
        for ln in (folder/name).read_text(encoding='utf8',errors='replace').splitlines():
            if not 'pf_prof part'in ln:continue
            matches=dict(re.findall(r'([a-z_]+) ([0-9.]+)',ln))
            if 'moe'in matches:ls.append({k:float(v)for k,v in matches.items()})
    return ls
def collect(where):
    import timeline12 as trace
    configs={};rows=[];tables={};stage={}
    for mode,folder in where.items():
        cfg=read(folder/'config.json');configs[mode]=cfg
        if cfg['trace']:trace.run(folder)
        stage[mode]=logs(folder)
        used=[]
        for p in folder.glob('*.json'):
            if p.name in ('usage.json','config.json','mcp.json')or p.name.endswith(('.trace.json','-samples.json')):continue
            item=read(p)
            if not isinstance(item,dict)or 'payload'not in item:continue
            used.append(item)
        for r in sorted(used,key=lambda z:z['index']):
            data=read(folder/(r['tag']+'-samples.json'))
            inject=dict(r,variant=mode,sample_digest=digest(enc(data)))
            if r['tag'].startswith('generate'):
                v=[int(x)for x in re.findall(r'\b\d{1,6}\b',r['answer'])]
                inject['sequence']=len(v)>=24 and v==list(range(1,len(v)+1))
                inject['exact_timed_prefix']=bool(r['answer']) and ', '.join(map(str,range(1,501))).startswith(r['answer'].lstrip())
            rows.append(inject)
            if r['marks']:
                tables[mode+'/'+r['tag']]=read(folder/(r['tag']+'.trace.json'))
    return configs,rows,tables,stage
def write(where):
    q,x,t,z=collect(where);s=tabulate(q,x)
    for name,obj in [('gpu-configs',q),('gpu-requests',x),('gpu-activity',t),('gpu-stages',z),('gpu-summary',s)]:save(OUT/(name+'.json'),obj)
    return s
def counts(seq):
    spec={k:v['calls']for k,v in seq.items()}
    return sum(spec.values())
def integrity(configs,rows):
    for name,cfg in configs.items():
        calls=[r for r in rows if r['variant']==name]
        assert calls and len({z['index']for z in calls})==len(calls)
        for z in calls:
            assert cfg['engine']==z['model']and cfg['ctx']==135168 and cfg['kv']=='q8'
            if z['reset']:assert z['cache']==0
            assert z['reply_sha']==digest(z['answer'].encode())
            if z['tag'].startswith('cold'):
                length=int(z['tag'][4:].split('-')[0])
                assert z['input_count']==z['prompt_tokens']==length
            if z['tag'].startswith('warm'):assert z['cache']>0
    for tag in {r['tag'] for r in rows if r['reset']}:
        assert len({r['payload']for r in rows if r['tag']==tag})==1,tag
    return True
