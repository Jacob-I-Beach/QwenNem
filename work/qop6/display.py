from base import *
from lessons import NOTES
from items import JOBS,GROUPS
import held
def population(arms,actual,results,jobs,pairs):
    out={}
    for k,t in jobs.items():
        cases={}
        partner=next(z for pair in pairs if k in pair for z in pair if k!=z)
        for a in arms:
            item=actual[k+a];g=next(x for x in results if x['id']==k+a)
            actions=[]
            for e in item['trace']:
                if e.get('event')!='call':continue
                path=e.get('args',{}).get('file_path',e.get('args',{}).get('path',''))if isinstance(e.get('args'),dict)else''
                name=e.get('name','').replace('mcp__local_workbench__','')
                actions.append(f"{e['observed_s']:.1f} s   {name}  {path}")
            files=item['files_after'].copy()
            if 'new_file'in g and g['new_file']['target']is not None:files['final.txt']=g['new_file']['target']
            cases[a]=dict(g,events=actions,after=files)
        out[k]=dict(family=t['family'],kind=next(iter(cases.values()))['kind'],prompt=t['prompt'],files=t['files'],
             other=partner,lesson=NOTES[k][0],rows=cases)
    return dict(arms=list(arms),ids=list(jobs),jobs=out,pairs=pairs)
def build():
    first=population('APE',read(OUT/'sessions.json'),read(OUT/'review.json')['rows'],JOBS,GROUPS)
    second=population('AF',read(OUT/'focus-sessions.json'),read(OUT/'fresh-review.json')['rows'],held.JOBS,held.PAIRS)
    first.update(design='Nine paired projects. Each request ran in a new native session under all three approaches. The 90-second deadline runs from submission through completion or a question.',
        note='Use the paired request button to see when the same initial files should lead to a different action. The review credits valid digest checks, separates status text from calculator data, and accepts accurate descriptions of missing observations.')
    second.update(design='Five new paired projects. A short request-only call to Qwen selects a goal. An advisory hint then goes into the full session. Each arm has the same 90 seconds.',
        note='The extra reader uses the same GPU and may displace useful cache state. Its prediction is shown even when the full agent chose a different action. A correct label earns no delivery credit on its own.')
    payload=enc(dict(primary=first,reader=second,prompt=read(OUT/'candidate-lock.json')['guidance'])).decode().replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    (OUT/'explorer.html').write_text((HERE/'board.html').read_text(encoding='utf8').replace('__DATA__',payload),encoding='utf8')
if __name__=='__main__':build()
