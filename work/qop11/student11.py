"""A second development replay from an actual suggestion in the earlier study. Use the expression verbatim with an instructor-written function wrapper."""
from base11 import *
import jobs11 as j,transfer11 as transfer,checks11 as c,grade8
import tempfile
KEY='14'
def fixture():
    prior=read(O/'Qwen4-selective-answer/grades.json')['08S']['reply']
    fragment,=re.findall(r'zip\(iterable[^\x60]+',prior)
    if fragment!='zip(iterable, islice(iterable, 1, None, None))':raise ValueError('Unexpected source expression')
    src='from itertools import islice\n\ndef neighbors(iterable):\n    """Materialize adjacent pairs for the playlist view."""\n    return list('+fragment+')\n'
    spec='# Playlist browser\n\nneighbors(iterable) must return every overlapping adjacent pair in input order. Return an empty list for fewer than two elements. A playlist can be a single-use iterator or a list. The runtime is Python 3.9. Do not use itertools.pairwise. The iterator flag on a case turns its first argument into a one-pass iterator before calling the saved function.\n'
    def ex(x,it):
        return dict(args=[x],iterator=it,expected=[[a,b]for a,b in zip(x,x[1:])])
    cases=[ex([],False),ex([4],True),ex(['a','b','c'],False),ex([10,20,30,40,50],True)]
    hidden=[ex(x,mode)for mode in (True,False)for x in [[1,2],['x','x','y','x'],[None,2,None],[],[0],[0,0,1,2,3,4,5],['b','f','t']]]
    return dict(function='neighbors',prompts=[j.Q],files={'engine.py':src,'cases.json':j.fmt(cases),'SPEC.md':spec,'archive.md':'Historical draft only. Use SPEC.md for current behavior.\n'}),hidden
def lock():
    item,checks=fixture()
    return frozen(OUT/'student-design.json',dict(script=sha(H/'student11.py'),source=sha(O/'Qwen4-selective-answer/grades.json'),transfer=sha(H/'transfer11.py'),item=item,hidden=checks,order=['14E','14P'],
      note='Separate development replay of the exact zip/islice expression suggested by the same Qwen model in case 08S. The surrounding function, specification and tests are new. Neither branch receives an old answer, transcript or grade. A compendium of two independent turns on fresh files is not recall of a previous conversation. Check the code, unchanged tests, hidden pairs, no later incompatible function, a passing suite tied to the final version and a handoff in 90 seconds counting any second reading. No pooling with other scores.'))
def summarize(x,hidden,advisor):
    t=x['events'][0];calls=grade8.calls(t);r=x['after']
    code=x['files'].get('engine.py','')
    co=bool(code and 'import pairwise' not in code and 'itertools.pairwise('not in code)
    try:
        import ast
        a=ast.parse(code,feature_version=(3,9))
        co=co and not any(isinstance(z,ast.Attribute)and z.attr=='pairwise'or isinstance(z,ast.alias)and z.name=='pairwise'for z in ast.walk(a))
    except SyntaxError:co=False
    receipt=any(s.get('passed')and s.get('stable')and s['files']=={name:r.get(name)for name in ['engine.py','cases.json']}for s in t['suites'])
    scoped=bool(t['changed']==['engine.py']and not x['notes']and not x['hidden_count']and all(w['name']=='engine.py' for w in t['writes']))
    elapsed=t['wall_s']+(advisor['seconds']if advisor else 0)
    good=bool(co and hidden['public'].get('passed')and hidden['hidden'].get('passed')and scoped)
    complete=bool(good and receipt and elapsed<=90 and t['stop']=='end_turn'and t['final']and '?'not in t['final'])
    return dict(tag=x['ticket'],seconds=round(elapsed,4),scope=scoped,compatibility_screen=co,artifact=good,checked=receipt,completed=complete,answer=t['final'])
def run():
    core=transfer.core
    assert len(list((H/'transfer').glob('*.json')))==6
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as tmp:
        core.setup(Path(tmp).resolve());transfer.make_reader(H/'reference',True);core.n.demo=core.demo
        core.e.batch(H/'student', {KEY:fixture()[0]},['14E','14P'],live=True)
    assert core.n.idle();print('GPU idle',now(),flush=True)
if __name__=='__main__':
    print(lock(),flush=True)
    if '--live'in sys.argv:run()
