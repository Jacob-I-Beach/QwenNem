"""Test the private bookmark, cold launch, and native phone credential without reading a chat."""
import json
import os
from pathlib import Path
import sys
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit,parse_qs
from urllib.request import Request,build_opener,ProxyHandler

from playwright.sync_api import sync_playwright

APP=Path(__file__).resolve().parents[2]/"outputs/Qwen4-local"
sys.path.insert(0,str(APP/"tools"))
import qwen_host as host


def main():
    cfg=host.load(host.CONFIG);wake=f"http://{cfg['address']}:{cfg['entry_port']}"
    remote=f"http://{cfg['address']}:{cfg['shell_port']}";op=build_opener(ProxyHandler({}))
    print("Before the browser tap: Windows Qwen open =",host.desktop() is not None,"model running =",host.model() is not None,flush=True)
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel="msedge",headless=True,args=["--disable-background-networking"])
        context=b.new_context(viewport={"width":390,"height":840},is_mobile=True,has_touch=True,service_workers="block")
        page=context.new_page();codes=[]
        def protect_private_chat(route):
            u=urlsplit(route.request.url);destination=f"{u.scheme}://{u.netloc}"
            if destination==wake:return route.continue_()
            # Do not mount the user's workspace, transcripts or attachment content.
            if destination==remote and u.path=="/":
                return route.fulfill(status=200,content_type="text/html",body="<title>Private handoff reached</title>")
            return route.abort()
        context.route("**/*",protect_private_chat)
        page.on("response",lambda r:codes.append((urlsplit(r.url).path,r.status)) if r.url.startswith(wake+"/") else None)
        page.goto(wake+"/");page.get_by_role("button",name="Open Qwen",exact=True).click()
        deadline=time.monotonic()+145
        while time.monotonic()<deadline and not page.url.startswith(remote+"/"):
            if any(status>=400 for _,status in codes):break
            page.wait_for_timeout(300)
        if not page.url.startswith(remote+"/"):
            raise RuntimeError("Private launch incomplete. HTTP stages: "+str(codes[-10:])+"; registered="+str(bool(host.current_entrance(cfg))))
        parts=parse_qs(urlsplit(page.url).fragment);credential=parts.get("token",[""])[0]
        if not credential:raise RuntimeError("Official remote listener link was missing its mobile credential.")
        print("Phone-sized browser followed the launch form to the official Qwen endpoint.",flush=True)
        b.close()
    try:op.open(remote+"/capabilities",timeout=5)
    except HTTPError as e:assert e.code in (401,403)
    else:raise RuntimeError("Remote API accepted an anonymous request.")
    headers={"Authorization":"Bearer "+credential}
    def api(path):
        with op.open(Request(remote+path,headers=headers),timeout=7) as response:return json.load(response)
    caps=api("/capabilities");providers=api("/workspace/providers");control=api("/remote-access")
    assert control.get("canManage") is False
    assert providers["current"]["modelId"] in ("qwen4-local","qwen4-local(openai)") and caps
    print("PASS independent mobile credential, protected native chat API, local model selection and restricted remote administration. No chat or media viewed.",flush=True)


if __name__=="__main__":main()
