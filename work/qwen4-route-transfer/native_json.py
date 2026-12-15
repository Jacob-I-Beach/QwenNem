"""Compare native JSON generation with ordinary replies and the same gold-free renderer."""
from collections import defaultdict
from pathlib import Path
import json
from urllib.request import Request
import assistant_runtime as ag
from local_client import LocalClient
import reply_format
import request_grade
import scoring
import study as st

class WithFormat:
    def __init__(self,opener,fmt):self.opener=opener;self.fmt=fmt
    def open(self,req,**kw):
        if req.full_url.endswith("/chat/completions"):
            b=json.loads(req.data);b["response_format"]=self.fmt
            req=Request(req.full_url,data=json.dumps(b,ensure_ascii=False).encode(),headers={"Content-Type":"application/json"})
        return self.opener.open(req,**kw)

def formatted(base,fmt):
    c=LocalClient(base);c.client=WithFormat(c.client,fmt);return c

def lock():
    dst=st.OUT/"native-json-design.json"
    if dst.exists():raise FileExistsError(dst)
    assert not list((st.HERE/"runs/replication").glob("*/*/receipt.json"))
    st.put(dst,{"utc":st.now(),"code":st.filehash(Path(__file__)),
      "design":"Matched high-thinking, no-tool, full-short-project answer calls on all 12 evidence tasks. Identical request and completion budget. Compare ordinary decoding versus native response_format json_object with no gold keys or values. Test the formatter on both. Use a separate nonce enum schema control to check the endpoint honors an actual generation constraint. Preserve HTTP rejection or invalid output. Separate syntax, non-citation values, citation set, whole response, total tokens, and time. These are answer-only trials, distinct from the primary tool-enabled jobs. Eight tasks are post-primary diagnostics; four project tasks are prospective on program lock.",
      "release_rule":"Keep the original live policy gate. Enable the post-renderer in the optional wrapper for the primary-selected fixed route only if it gains at least three successes on primary and two on replication with zero pass-to-fail changes for that route in either set. Changes to native serving require further live tool-interaction tests."})

def run():
    assert st.get(st.OUT/"native-json-design.json")["code"]==st.filehash(Path(__file__))
    result=[]
    with st.laboratory("native-json") as ordinary:
        nonce="WREN-COBALT-419"
        enum={"type":"json_schema","json_schema":{"name":"probe","strict":True,"schema":{"type":"object",
             "properties":{"tag":{"type":"string","enum":[nonce]}},"required":["tag"],"additionalProperties":False}}}
        test=formatted(ordinary.base,enum);test.reset()
        try:
            msg,meta=test.chat([{"role":"user","content":"Write only the word orange as ordinary text."}],[],False,50,60)
            control={"visible":msg["content"],"matches_nonce":ag.decode(msg["content"])=={"tag":nonce},"metadata":meta}
        except Exception as err:control={"matches_nonce":False,"error":str(err)[:300]}
        object_client=formatted(ordinary.base,{"type":"json_object"})
        object_client.reset()
        try:
            testmsg,_=object_client.chat([{"role":"user","content":"Return a small JSON object with quantity equal to 2."}],[],False,60,60)
            control["object_mode_supported"]=isinstance(json.loads(testmsg["content"]),dict)
        except Exception as err:control["object_mode_supported"]=False;control["object_error"]=str(err)[:300]
        st.put(st.OUT/"native-json-control.json",control)
        for i,(_,p,c) in enumerate(sorted((v for v in st.items() if v[2]["type"]=="evidence"),key=lambda r:ag.digest(st.key(r[1],r[2])))):
            packet,_=ag.assemble(c["question"],p["files"],"think")
            msgs=[{"role":"system","content":"Answer the user's evidence question from the supplied project. Use the requested output format."},{"role":"user","content":packet}]
            for kind in (("ordinary","json_object") if i%2==0 else ("json_object","ordinary")):
                dst=st.HERE/"native-json"/p["name"]/(kind+".json")
                if dst.exists():result.append(st.get(dst));continue
                if kind=="json_object" and not control["object_mode_supported"]:continue
                client=object_client if kind=="json_object" else ordinary;client.reset()
                try:
                    msg,m=client.chat(msgs,[],True,1000,180);raw=msg["content"] or ""
                except Exception as err:
                    raw="";m={"finish":"error","error":str(err)[:300],"wall_s":None,"usage":{}}
                rendered,how=reply_format.render(c["question"],raw,p["files"])
                def evaluate(text):
                    try:v=json.loads(text);pure=isinstance(v,dict)
                    except (ValueError,TypeError):pure=False
                    try:v=ag.decode(text)
                    except (ValueError,TypeError):v={}
                    if not isinstance(v,dict):v={}
                    g=c["answer"]
                    return {"pure_object":pure,"noncitation_values":scoring.value_ok({k:a for k,a in v.items() if k!="sources"},{k:a for k,a in g.items() if k!="sources"}),
                           "source_set":scoring.value_ok(v.get("sources"),g.get("sources"),"sources"),
                           "requested_answer":request_grade.artifact_matches(text,c) and m.get("finish") not in ("error","length")}
                row={"job":st.key(p,c),"split":p["split"],"condition":kind,"original":evaluate(raw),"formatted":evaluate(rendered),"renderer":how,
                     "raw":raw,"metadata":m}
                st.put(dst,row);result.append(row);print("Native format",p["name"],kind,row["original"]["requested_answer"],flush=True)
    st.put(st.OUT/"native-json-results.json",{"utc":st.now(),"control":control,"rows":result})

if __name__=="__main__":
    import sys
    lock() if sys.argv[1]=="lock" else run()
