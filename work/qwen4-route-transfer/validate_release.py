"""Verify local rendering, model-policy parity and portable bundle contents."""
from pathlib import Path
import json
import subprocess
import sys
import zipfile
import study as st
import assistant_runtime as ag
import transfer_learning as tl

def run():
    from playwright.sync_api import sync_playwright
    app=st.OUT/"local-assistant";zip_path=st.OUT/"desktop-project-assistant.zip"
    with zipfile.ZipFile(zip_path) as z:
        assert z.testzip() is None
        for n in z.namelist():assert z.read(n)==(app/n).read_bytes()
    fn,lesson=tl.locked()
    inputs=[(c["question"],ag.visible_manifest(p["files"])) for _,p,c in st.items()]
    script="import json,sys,packaged_policy as p; rows=json.load(sys.stdin); print(json.dumps([[p.choose(q,m),p.lesson(q,m)] for q,m in rows]))"
    test=subprocess.run([sys.executable,"-c",script],cwd=app,input=json.dumps(inputs),text=True,capture_output=True,check=True,timeout=30)
    native=json.loads(test.stdout)
    assert native==[[fn(q,m),lesson(q,m)] for q,m in inputs]
    edge=Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
    errors=[];widths=[390,1180];tmp=st.HERE/"page-check";tmp.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=str(edge),headless=True,args=["--disable-gpu","--disable-background-networking"])
        ctx=b.new_context(offline=True);page=ctx.new_page();page.on("pageerror",lambda e:errors.append(str(e)))
        for width in widths:
            page.set_viewport_size({"width":width,"height":980})
            page.goto((st.OUT/"report.html").as_uri(),wait_until="load")
            assert page.locator("h1").count()==1 and page.locator("table").count()>=8
            assert page.locator("img").evaluate_all("xs=>xs.every(x=>x.complete && x.naturalWidth>0)")
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.screenshot(path=str(tmp/"report-preview.png"));b.close()
    assert not errors
    st.put(st.OUT/"viewer-check.json",{"utc":st.now(),"offline_viewport_widths":widths,"page_errors":errors,
           "installed_vs_zip_byte_identical":True,"packaged_policy_and_lesson_parity_jobs":len(inputs)})
    print("Offline report layout, graphic and package parity verified for",len(inputs),"jobs.")

if __name__=="__main__":run()
