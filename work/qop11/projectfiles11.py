"""Export only the bounded, recorded synthetic project files. No model code is loaded or run."""
from base11 import *
import zipfile,contextlib
def make():
    entries={}
    def files(p,files):
        for n,s in files.items():
            assert n in ('cases.json','engine.py','SPEC.md','archive.md') and isinstance(s,str)
            entries[p+'/'+n]=s.encode()
    sessions=read(OUT/'sessions.json');cases=read(OUT/'protocol.json')['cases']
    for k,job in cases.items():
        prefix='projects/'+k
        files(prefix+'/start',job['item']['files'])
        for a in 'CE':files(prefix+('/compact'if a=='C'else'/detailed'),sessions[k+a]['files'])
    files('projects/05/detailed-repeat',read(OUT/'repeat.json')['receipt']['files'])
    for setname,design in [('transfer','transfer-protocol'),('student','student-design')]:
        collection=read(OUT/(setname+'-results.json'));plan=read(OUT/(design+'.json'))
        for k,v in collection.items():
            item=plan['projects'][k[:2]]['item']if setname=='transfer'else plan['item']
            base='projects/'+k[:2]
            files(base+'/start',item['files'])
            files(base+('/detailed'if k.endswith('E')else'/independent-reading'),v['session']['files'])
    plan=read(OUT/'hold-protocol.json')
    for tag,trial in read(OUT/'hold-results.json').items():
        k=tag[:2];path='projects/'+k
        files(path+'/start',plan['projects'][k]['item']['files'])
        files(path+('/with-hold-policy'if tag.endswith('G')else '/detailed'),trial['session']['files'])
    entries['README.md']=(H/'project-guide.md').read_bytes()
    entries['manifest.json']=enc({f:digest(b)for f,b in entries.items()})
    return entries
def save_project():
    entries=make()
    tmp=H/'project.tmp'
    with zipfile.ZipFile(tmp,'w')as z:
        for k,b in sorted(entries.items()):z.writestr(zipfile.ZipInfo(k,(2026,12,13,11,0,0)),b,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(tmp)as z:
        assert not z.testzip()and len(z.namelist())==len(entries)
        assert all(entries[k]==z.read(k)for k in entries)
    tmp.replace(OUT/'project-snapshots.zip')
    print('Saved',len(entries),'fixture files and index.')
if __name__=='__main__':save_project()
