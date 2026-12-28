"""Bind D3's same-named course module before the archived D1 imports change sys.path."""
import runpy
from local import ROOT,read,require
import course
assert (ROOT/'course.py').samefile(course.__file__)
for name in ('course.py','course.json','fit.py'):
    require(ROOT/name,read(ROOT/'d3-plan.json')['files'][name])
print('D3 course module verified and preloaded',flush=True)
runpy.run_path(str(ROOT/'fit.py'),run_name='__main__')
