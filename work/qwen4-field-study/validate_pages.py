"""Check offline ballot function, report links and narrow/wide layouts."""
import argparse
from pathlib import Path
from urllib.parse import unquote,urlparse
from playwright.sync_api import sync_playwright
import ballot
import field as f


def validate(report=False):
    browser_exe=Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
    tmp=f.HERE/"page-check";tmp.mkdir(exist_ok=True)
    events=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=str(browser_exe),headless=True,args=["--disable-gpu","--disable-background-networking"])
        ctx=browser.new_context(viewport={"width":1100,"height":850},accept_downloads=True,offline=True)
        page=ctx.new_page();page.on("pageerror",lambda e:events.append(str(e)))
        page.goto((f.OUT/"preference-ballot.html").as_uri())
        assert page.locator("article").count()==8
        assert "0 of 8" in page.locator("#status").inner_text()
        page.locator('input[name="R01"][value="both"]').check()
        page.locator('input[name="R02"][value="neither"]').check()
        page.locator('input[name="R02"][value="skip"]').check()
        assert "1 of 8" in page.locator("#status").inner_text()
        with page.expect_download() as dl:page.get_by_role("button",name="Export votes").click()
        path=tmp/"smoke-test-votes.json";dl.value.save_as(path)
        score=ballot.validate(path);assert score["recorded"]==1 and score["counts"]["both"]==1
        paths=["preference-ballot.html"]+(["report.html"] if report else [])
        displays=[]
        for name in paths:
            page.goto((f.OUT/name).as_uri())
            for width in (1230,390):
                page.set_viewport_size({"width":width,"height":840})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),(name,width)
                displays.append({"page":name,"css_pixels":width})
            for href in page.locator("a[href]").evaluate_all("nodes=>nodes.map(n=>n.getAttribute('href'))"):
                url=urlparse(href)
                if not url.scheme and url.path:assert (f.OUT/unquote(url.path)).is_file(),href
        browser.close()
    assert not events,events
    f.put(tmp/"validation.json",{"offline":True,"layouts":displays,"ballot_pairs":8,"export_test":"one synthetic QA vote round-tripped","errors":events})
    print("Offline layout and ballot export verified",len(displays),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--report",action="store_true")
    validate(p.parse_args().report)
