from paths15 import *
import study15 as w
def prep(group):
    w.stock.CACHE=H/('cache-'+group)
    kernels=w.stock.CACHE/'rusting_strata'
    kernels.mkdir(exist_ok=False,parents=True)
    for p in (H.parent/'qop2/cache/rusting_strata').glob('*.cubin'):
        try:os.link(p,kernels/p.name)
        except OSError:shutil.copyfile(p,kernels/p.name)
def primary():
    prep('discovery')
    assert w.plan()==sha(OUT/'plan.json')
    q=read(OUT/'plan.json')
    print('Selected',w.g.pick(w.run('discovery',q['cases'],[(k,m,False)for k,m in q['order']])))
if __name__=='__main__':primary()
