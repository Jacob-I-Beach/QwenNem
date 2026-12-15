"""Export paired intervention records without redistributing source passages."""
import json
from pathlib import Path
from corpus import RESULT
from analyze import read


def table(path): return {(r['id'],r['condition']):r for r in read(path)}


def main():
    rows=[]
    def common(kind,origin,scale,a,b):
        return {'kind':kind,'sample':origin,'model':scale,'id':a['id'],'baseline':a['condition'],'intervention':b['condition'],
                'before_prompt_sha256':a['prompt_sha256'],'after_prompt_sha256':b['prompt_sha256'],
                'before_reader_tokens':a['usage']['prompt_tokens'],'after_reader_tokens':b['usage']['prompt_tokens'],
                'before_wall_seconds':a['wall_seconds'],'after_wall_seconds':b['wall_seconds']}
    for scale,suff in [('1.5B',''),('7B','-7b')]:
        for label,stem in [('music','qa'),('audit','audit')]:
            q=table(RESULT/f'reader-{stem}{suff}.jsonl'); retrieval={r['id']:r for r in read(RESULT/f'{label}.jsonl')}
            for (uid,mode),b in sorted(q.items()):
                if mode=='small': continue
                a=q[uid,'small']; row=common('reading_packet',label,scale,a,b); r=retrieval[uid];
                after_vis=r['complete'].get(mode,0 if mode=='closed' else 1)
                row.update(before_complete_sources=r['complete']['small'],after_complete_sources=after_vis,
                           before_f1=a['f1'],after_f1=b['f1'],delta_f1=b['f1']-a['f1'],before_em=a['em'],after_em=b['em'])
                rows.append(row)
        y=table(RESULT/f'reader-years{suff}.jsonl')
        for (uid,mode),b in sorted(y.items()):
            if mode=='original': continue
            a=y[uid,'original']; row=common('year_intervention','year_probe',scale,a,b)
            row.update(before_correct=a['correct'],after_correct=b['correct'],both_correct=a['correct']*b['correct'],target_changed=mode=='target',after_said_original=b['said_old']); rows.append(row)
        nested=read(RESULT/f'reader-nested{suff}.jsonl')
        for sample,stem in [('music','qa'),('audit','audit')]:
            original=table(RESULT/f'reader-{stem}{suff}.jsonl'); p={r['id']:r for r in read(RESULT/f'{sample}-packing.jsonl')}
            for b in (v for v in nested if v['sample']==sample):
                uid=b['id']; a=original[uid,'medium']; row=common('packing_rule',sample,scale,a,b)
                row.update(before_complete_sources=p[uid]['complete']['medium'],after_complete_sources=p[uid]['complete']['nested_medium'],
                           before_f1=a['f1'],after_f1=b['f1'],delta_f1=b['f1']-a['f1'],before_em=a['em'],after_em=b['em']); rows.append(row)
        if (RESULT/f'reader-mem{suff}.jsonl').is_file():
            memory=table(RESULT/f'reader-mem{suff}.jsonl')
            for (uid,mode),b in memory.items():
                if mode=='medium':continue
                a=memory[uid,'medium']; row=common('memory_reading','mem_short_target',scale,a,b)
                row.update(before_f1=a['f1'],after_f1=b['f1'],delta_f1=b['f1']-a['f1'],before_em=a['em'],after_em=b['em'],before_complete_sources=a['complete_sources'],after_complete_sources=b['complete_sources']); rows.append(row)
    cache=read(RESULT/'reader-cache.jsonl'); c={(r['id'],r['rep'],r['condition']):r for r in cache}
    for (uid,rep,mode),b in sorted(c.items()):
        if mode=='full_fresh': continue
        a=c[uid,rep,'full_fresh']; row=common('serving_state','cache_probe','1.5B',a,b)
        row.update(repetition=rep,before_cached=a['timings']['cache_n'],after_cached=b['timings']['cache_n'],before_prompt_ms=a['timings']['prompt_ms'],after_prompt_ms=b['timings']['prompt_ms'],before_f1=a['f1'],after_f1=b['f1']); rows.append(row)
    growth=table(RESULT/'growth-cache.jsonl')
    for (uid,mode),b in sorted(growth.items()):
        if not mode.startswith('nested'): continue
        a=growth[uid,mode.replace('nested','medium')]; row=common('packing_and_cache','growth_probe','1.5B',a,b)
        row.update(before_cached=a['timings']['cache_n'],after_cached=b['timings']['cache_n'],before_prompt_ms=a['timings']['prompt_ms'],after_prompt_ms=b['timings']['prompt_ms'],
                   before_complete_sources=a['complete_sources'],after_complete_sources=b['complete_sources']); rows.append(row)
    expected=3780 if (RESULT/'reader-mem-7b.jsonl').is_file() else 3024
    assert len(rows)==expected
    with (RESULT/'paired-interventions.jsonl').open('w',encoding='utf-8') as f:
        for row in rows: f.write(json.dumps(row,separators=(',',':'))+'\n')
    print(len(rows),'paired records')


if __name__=='__main__': main()
