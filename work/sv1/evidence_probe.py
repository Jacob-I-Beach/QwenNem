"""Test what an unchanged request can actually see in the two archived readers."""
from design import *
import collections
def probe():
    queries={'model':['model size, active parameters, context length, benchmarks, memory requirements, quantization',
        'max_position_embeddings layer_types full_attention sliding_attention audio_config',
        'max_position_embeddings layer_types full_attention sliding_attention num_hidden_layers audio_config',
        'What is the context length and attention pattern? Does it have audio?',
        'text_config.num_hidden_layers layer_types max_position_embeddings sliding_window'],
        'tray':['Kite S Kite X sheet capacity maximum width tray mass',
        'Kite S and X capacities and maximum widths and weights',
        'mass kg weight','sheet capacity','tray mass maximum width load capacity']}
    rows=[]
    for domain in queries:
        for j,focus in enumerate(queries[domain]):
            for arm in ('passage','structured'):
                a=Archive(domain,arm)
                for code,d in a.docs.items():
                    o=a.dispatch('read_source',{'url':d['url'],'focus':focus})
                    pieces=o.get('passages',[])
                    text='\n'.join(pieces)
                    checks={}
                    if domain=='model':
                        data=json.loads(d['raw']);cfg=data.get('text_config',data)
                        # A complete, contiguous copy can support a count. Do not count repeated word fragments as layers.
                        arr=cfg['layer_types'];arr_raw=re.sub(r'\s+','',json.dumps(arr))
                        contains_full='layer_types' in text and arr_raw in re.sub(r'\s+','',text)
                        counts=collections.Counter(arr)
                        hist=any('layer_types, count over all' in z and all('"'+k+'": '+str(v) in z for k,v in counts.items()) for z in pieces)
                        checks['position_key_and_value']=bool(re.search('"?(?:text_config\\.)?max_position_embeddings"?\\s*[:=]\\s*'+str(cfg['max_position_embeddings']),text))
                        checks['complete_counts']=contains_full or hist
                        if code=='G':
                            checks['audio_null']=bool(re.search('audio_config"?\\s*[:=]\\s*null',text))
                    else:
                        checks['capacity_values']=all(re.search(rf'\b{v}\b',text) for v in (45,72))
                        checks['width_values']=all(re.search(rf'\b{v}\b',text) for v in (220,298))
                        checks['mass_value']='1.1' in text
                        checks['headers_available']=all(k in text for k in ('Kite S','Kite X','Kite XL'))
                    rows.append(dict(domain=domain,source=code,reader=arm,focus=focus,query=j+1,source_hash=d['sha256'],
                             length_chars=len(text),checks=checks,all_fields=all(checks.values()),excerpts=pieces))
    for domain in queries:
        for arm in ('passage','structured'):
            part=[r for r in rows if r['domain']==domain and r['reader']==arm]
            print(domain,arm,sum(x['all_fields'] for x in part),len(part),sum(r['length_chars'] for r in part))
    save(DEST/'reader-probe.json',dict(method='Five fixed queries per document. Checks only for field availability, not model correctness. Repeated queries are correlated. A source with a partial array cannot prove counts. Copies of column headings and numbers are a necessary but not always sufficient condition for table interpretation. The candidate ignores query focus within the tested narrow schemas. Character counts include the returned passages, excluding common envelope.',count=len(rows),probes=rows))
if __name__=='__main__':probe()
