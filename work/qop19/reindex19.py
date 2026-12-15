"""Post-copy checks for both offline indexes and the actual handoff files."""
from paths19 import *
import zipfile,re
from pack19 import BASE,SHARE,DOCS
from export19 import BASEFILE,ARCHIVE
from urllib.parse import unquote
def verify():
    raw=read(BASE/'verified.json')
    assert sha(SHARE/ARCHIVE)==raw['zip']and sha(SHARE/BASEFILE)==raw['program']
    assert all(sha(BASE/'outputs'/k)==sha(O/k) for k in DOCS)
    assert sha(BASE/'outputs'/OUT.name/'research-kit.zip')==read(OUT/'package.json')['digest']
    check=[]
    for html,local in [('OPEN.html',True),('OPEN.html',False)]:
        with zipfile.ZipFile(SHARE/ARCHIVE)as z:
            if local:txt=(BASE/html).read_text('utf8')
            else:
                txt=z.read(html).decode('utf8')
                assert all(('outputs/'+k)in z.namelist()for k in DOCS)
                assert z.read(BASEFILE)==(SHARE/BASEFILE).read_bytes()
                assert not any(k.endswith(('.exe','.env','.sqlite','.pfx','.jpg','.png','.mp4','.pt','.gguf','.safetensors'))for k in z.namelist())
                for line in z.read('SHA256SUMS').decode().splitlines():
                    sig,k=line.split('  ',1);assert digest(z.read(k))==sig
            hrefs=[unquote(x)for x in re.findall(r'href="([^"]+)"',txt)]
            assert len(hrefs)>90 and len(set(hrefs))>90
            for path in hrefs:
                if local:assert (BASE/path).is_file(),path
                else:assert path in z.namelist(),path
            check.append(dict(local=local,links=len(hrefs),studies=txt.count('<article ')))
    assert [int(x)for x in re.findall(rb'(?m)^- \*\*(\d{2,3})\. ',(SHARE/BASEFILE).read_bytes())]==list(range(1,110))
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw:
        c=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        errors=[]
        try:
            v=c.new_page();v.set_default_timeout(5000);v.on('pageerror',lambda msg:errors.append(str(msg)))
            for w in (1360,390):
                v.set_viewport_size(dict(width=w,height=835))
                v.goto((BASE/'OPEN.html').as_uri())
                assert v.locator('article:visible').count()==check[0]['studies']
                v.fill('#q','daily controls');assert v.locator('article:visible').count()==1
                v.fill('#q','');v.select_option('#f',label='Weights and routing')
                assert v.locator('article:visible').count()>=6
                assert v.evaluate('document.documentElement.scrollWidth<=innerWidth')
        finally:c.close()
        assert not errors
    print(check);print(raw);print('MiB free',shutil.disk_usage(H).free//2**20)
    save(H/'builds/index-audit.json',dict(at=now(),verification=raw,checks=check))
if __name__=='__main__':verify()
