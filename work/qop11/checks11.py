"""Only exercise files from the temporary lab root. Never import model code. Guest has no network or project filesystem."""
from base11 import *
import stat,copy,contextlib
sys.path.insert(0,str(APP/'tools'))
sys.path.insert(1,str(TRIAL))
import guest10,workbench
from dispute10 import enrich
CODE='engine.py'
TEST='cases.json'
SPEC='SPEC.md'
def contents(project,name):
    if name not in (CODE,TEST,SPEC):raise ValueError('Unknown project entry')
    root=project.resolve(strict=True);p=root/name
    if not p.is_file()or p.is_symlink()or p.resolve()!=p or p.stat().st_nlink!=1 or p.stat().st_size>7000 or getattr(p.lstat(),'st_file_attributes',0)&1024:raise ValueError('Absent or unsupported project file')
    return p.read_bytes()
def load_pair(project):
    a,b=[contents(project,k)for k in (CODE,TEST)]
    return a.decode('utf8'),b.decode('utf8'),{CODE:digest(a),TEST:digest(b)}
def evaluate(src,tests,fn):
    checks=json.loads(tests)
    if not isinstance(checks,list)or not all(isinstance(t,dict)for t in checks):raise ValueError('The suite must be a JSON array.')
    raw=guest10.run(src,fn,checks)
    return raw,checks
def report(raw,tests,version,arm,stable=True):
    earlier=copy.deepcopy(raw)
    if earlier.get('status')=='tested':
        # Original and enriched conditions get the same observed outputs and can read the full cases file.
        if arm=='E':earlier=enrich(earlier,tests)
        earlier['count']=len(earlier['cases'])
        earlier['failures']=[z for z in earlier.pop('cases')if not z['passed']]
    earlier.update(files=version,stable=stable)
    return earlier
def run(project,fn,arm):
    src,tests,version=load_pair(project)
    before,checks=evaluate(src,tests,fn)
    stable=version==load_pair(project)[2]
    return report(before,checks,version,arm,stable)
def initial(project,fn):
    src,tests,v=load_pair(project)
    result,checks=evaluate(src,tests,fn)
    assert result['status']=='tested'and sum(not x['passed']for x in result['cases'])==1
    return {a:report(result,checks,v,a)for a in 'CE'}
def observed_files(project):
    return {n:contents(project,n).decode('utf8')for n in (CODE,TEST,SPEC) if (project/n).is_file()}
