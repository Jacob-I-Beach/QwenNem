"""Exercise the staged tools through stdio MCP with an isolated profile and synthetic files."""
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CAT=ROOT/"outputs/Qwen4-tool-catalog"
sys.path.insert(0,str(CAT))
from desk import BY_NAME,DEFS
from intent_hint import cue,run as hook

def save(p,v):
    t=p.with_suffix(".part");t.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf8");t.replace(p)

def fixture_files(w):
    (w/"lots.csv").write_text('group,price,job\nblue,1.25,A\nred,7.5,B\nblue,2.75,C\nblue,,A\n',encoding="utf8")
    (w/"approved.tsv").write_text('job\tapproval\nA\tyes\nC\tyes\nD\tpending\n',encoding="utf8")
    (w/"a.md").write_text("# Main\nA verified line.\n\x60\x60\x60text\n# just code\n\x60\x60\x60\n## Next\n",encoding="utf8")
    (w/"b.md").write_text("# Main\nA new line.\n",encoding="utf8")
    (w/"before.json").write_text('{"a/b":{"~k":[true,12]},"flag":false}',encoding="utf8")
    (w/"after.json").write_text('{"a/b":{"~k":[1,12]},"flag":false,"new":null}',encoding="utf8")
    (w/"code.py").write_text('raise RuntimeError("A static outline must never execute me")\nclass Box:\n    async def area(self):\n        pass\n',encoding="utf8")
    xml='<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Field notes</w:t></w:r></w:p><w:p><w:r><w:t>Signed blue.</w:t></w:r></w:p></w:body></w:document>'
    with zipfile.ZipFile(w/"notes.docx","w") as z:z.writestr("word/document.xml",xml)
    from openpyxl import Workbook
    b=Workbook();sheet=b.active;sheet.title="Runs";sheet.append(["ID","Count"]);sheet.append(["A",4]);sheet.append(["B","=B2+1"]);b.create_sheet("Archive");b.save(w/"runs.xlsx");b.close()
    from pypdf import PdfWriter
    from pypdf.generic import NameObject,DictionaryObject,DecodedStreamObject
    out=PdfWriter();page=out.add_blank_page(300,300)
    font=DictionaryObject({NameObject("/Type"):NameObject("/Font"),NameObject("/Subtype"):NameObject("/Type1"),NameObject("/BaseFont"):NameObject("/Helvetica")})
    page[NameObject("/Resources")]=DictionaryObject({NameObject("/Font"):DictionaryObject({NameObject("/F1"):out._add_object(font)})})
    body=DecodedStreamObject();body.set_data(b"BT /F1 12 Tf 20 210 Td (SPRING RECEIPT) Tj ET");page[NameObject("/Contents")]=out._add_object(body)
    out.add_blank_page(300,300);out.write(w/"memo.pdf")

@contextmanager
def server(home,workspace):
    env=dict(os.environ,QWEN_HOME=str(home))
    p=subprocess.Popen([sys.executable,"-I","-B",str(CAT/"desk.py")],cwd=workspace,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                       stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW,text=True,encoding="utf8")
    seq=0
    def rpc(method,params):
        nonlocal seq
        seq+=1;p.stdin.write(json.dumps({"jsonrpc":"2.0","id":seq,"method":method,"params":params})+"\n");p.stdin.flush()
        result=json.loads(p.stdout.readline());assert result["id"]==seq
        return result["result"]
    try:yield rpc
    finally:p.stdin.close();p.wait(timeout=10);p.stdout.close()

def ticket(home,workspace,name,args,wrapped=False):
    actual="mcp__local_desk__"+name
    ev={"hook_event_name":"PreToolUse","cwd":str(workspace),"tool_name":"tool_call" if wrapped else actual,
        "tool_input":{"name":actual,"arguments":args} if wrapped else args}
    p=subprocess.run([sys.executable,"-I","-B",str(CAT/"desk.py"),"--bind"],env=dict(os.environ,QWEN_HOME=str(home)),
                     input=json.dumps(ev),text=True,capture_output=True,check=True,timeout=8,creationflags=subprocess.CREATE_NO_WINDOW)
    a=json.loads(p.stdout)["hookSpecificOutput"]["updatedInput"];return a["arguments"] if wrapped else a

def main():
    checks=[];names=set()
    with tempfile.TemporaryDirectory(prefix="owned-stdio-",dir=HERE) as tmp:
        root=Path(tmp).resolve();home=root/"profile";w=root/"project";w.mkdir();home.mkdir();fixture_files(w)
        (root/"outside.txt").write_text("out of scope");(w/".hidden").write_text("hidden")
        before={p.name:sha256(p.read_bytes()).hexdigest() for p in w.iterdir() if p.is_file()}
        with server(home,w) as rpc:
            assert rpc("initialize",{"protocolVersion":"2024-11-05"})["serverInfo"]["name"]=="local_desk"
            specs=rpc("tools/list",{})["tools"];assert len(specs)==20 and all(s["annotations"]["readOnlyHint"] for s in specs)
            def call(name,args,*,bind=True,error=False,wrapped=False):
                if bind and BY_NAME[name][1]:args=ticket(home,w,name,args,wrapped)
                response=rpc("tools/call",{"name":name,"arguments":args})
                assert response["isError"]==error,(name,response)
                checks.append({"tool":name,"result":"expected error" if error else "success"})
                if not error:names.add(name);return json.loads(response["content"][0]["text"])
            def file(n,f,**a):return call(n,{"path":f,**a})
            assert file("inspect_table","lots.csv")["total_rows"]==4
            filt=file("filter_rows","lots.csv",column="group",equals="blue",columns=["job"],limit=2);assert filt["matches"]==3 and filt["more"]
            stats=call("summarize_column",{"path":"lots.csv","operation":"sum","column":"price","group_by":"group"},wrapped=True)
            assert [(g["group"],g["blank_values"],g["result"]) for g in stats["groups"]]==[("blue",1,"4.00"),("red",0,"7.5")]
            assert file("summarize_column","lots.csv",operation="count")["groups"][0]["result"]==4
            keys=call("compare_table_keys",{"left":"lots.csv","right":"approved.tsv","left_column":"job","right_column":"job"})
            assert keys["left_only"]["sample"]==["B"] and keys["right_only"]["sample"]==["D"] and keys["duplicate_keys_left"]["sample"]==["A"]
            assert [s["name"] for s in file("list_worksheets","runs.xlsx")["sheets"]]==["Runs","Archive"]
            assert file("read_cells","runs.xlsx",sheet="Runs",range="A2:B3")["values"]==[["A",4],["B","=B2+1"]]
            assert [h["at"] for h in file("document_outline","a.md")["headings"]]==[1,6]
            assert file("document_outline","notes.docx")["headings"][0]["title"]=="Field notes"
            assert file("document_excerpt","notes.docx",start=2,count=1)["excerpt"]==[{"at":2,"text":"Signed blue."}]
            assert file("verify_quote","a.md",quote="A verified line.")["start"]==2
            assert file("verify_quote","a.md",quote="A guessed line.")["matched"] is False
            assert "SPRING RECEIPT" in file("pdf_page_text","memo.pdf",page=1)["text"] and file("pdf_page_text","memo.pdf",page=2)["status"]=="no_text_layer"
            assert not call("diff_text",{"left":"a.md","right":"b.md"})["text_identical"]
            assert file("preview_text_change","a.md",old="verified",new="checked")["selection"]=="unique"
            assert file("json_lookup","before.json",pointer="/a~1b/~0k/0")["value"] is True
            assert not file("json_lookup","before.json",pointer="/A")["found"]
            delta=call("json_changes",{"left":"before.json","right":"after.json"});assert {x["pointer"] for x in delta["changes"]}=={"/new","/a~1b/~0k/0"}
            assert [x["name"] for x in file("python_outline","code.py")["definitions"]]==["Box","Box.area"]
            assert call("convert_units",{"value":"32","from_unit":"F","to_unit":"C"})["exact_fraction"]=="0"
            assert call("convert_units",{"value":"1","from_unit":"GiB","to_unit":"B"})["value"]=="1073741824"
            assert call("convert_timezone",{"timestamp":"2025-11-02T06:30:00Z","zone":"America/New_York"})["fold"]==1
            assert call("elapsed_time",{"start":"2025-11-02T01:30:00-04:00","end":"2025-11-02T01:30:00-05:00"})["microseconds"]==3600000000
            assert call("business_days",{"start_date":"2025-01-03","end_date":"2025-01-07","holidays":["2025-01-06"]})["business_days"]==1
            assert call("compare_versions",{"left":"v2.0.0-rc.10","right":"2.0.0-rc.2"})["relation"]=="newer"
            assert call("compare_versions",{"left":"1.2.3+one","right":"1.2.3+two"})["relation"]=="equal precedence"
            for path in ("../outside.txt",str(root/"outside.txt"),".hidden","absent.md"):
                call("document_excerpt",{"path":path},error=True)
            call("document_excerpt",{"path":"a.md"},bind=False,error=True)
            forged=ticket(home,w,"verify_quote",{"path":"a.md","quote":"Main"})
            call("document_excerpt",{"path":"a.md","scope_ticket":forged["scope_ticket"]},bind=False,error=True)
            expire=ticket(home,w,"document_excerpt",{"path":"a.md"})
            with sqlite3.connect(home/"workbench-scope.sqlite3") as db:db.execute("UPDATE roots SET born=0 WHERE ticket=?",(expire["scope_ticket"],))
            db.close();call("document_excerpt",expire,bind=False,error=True)
            for name,a in (("filter_rows",{"path":"lots.csv","column":"absent","equals":"blue"}),("read_cells",{"path":"runs.xlsx","sheet":"Runs","range":"A1:Z30"}),
                           ("json_lookup",{"path":"before.json","pointer":"/invalid~x"}),("convert_units",{"value":"10","from_unit":"s","to_unit":"m"}),
                           ("elapsed_time",{"start":"2026-01-01T12:00:00","end":"2026-01-01T13:00:00Z"}),("compare_versions",{"left":"3.0.0-01","right":"3.0.0"})):
                call(name,a,error=True)
        assert before=={p.name:sha256(p.read_bytes()).hexdigest() for p in w.iterdir() if p.is_file()}
    cases=[
        ("Jello, how are you?","greeting"),("Hlelo, how is it going?","greeting"),("Helo, how are you doing today?","greeting"),
        ("Does Qwen4 support a longer context window?","verify_entity"),("What is Qwen4?","verify_entity"),
        ("What are the official specs of Nimbus7-Pro?","verify_entity"),("Is Python 3.12 compatible with this release?","verify_entity"),
        ("Does jello.json contain a name field?","local_reference"),("Read the current settings in profiles/jello.toml.","local_reference"),
        ("Does the Quill4 entry in my repository have a version field?","local_reference"),
        ("Using only this excerpt, what is Quill4's version?","supplied_evidence"),
        ("Do not search the web. Does Quill4 support this feature?","supplied_evidence"),
        ("Does the supplied page https://docs.example.test/guide describe Nimbus7 support?","supplied_web_source"),
        ("I wrote 4, 9 and 11 on my iPhone 18. What is their median?",None),
        ("I bought jello for dessert. What rhymes with lime?",None),("Compare 12 km/h to 7 mph.",None),
        ("Jello is the name of my rabbit.",None),("How are you doing?",None)]
    for prompt,expected in cases:
        result=cue(prompt);assert (result[0] if result else None)==expected,prompt
    assert hook({"hook_event_name":"UserPromptSubmit","prompt":"Does Qwen4 exist?"})=={}
    assert names==set(BY_NAME)
    out={"tools_exercised":len(names),"successful_tool_calls":sum(v["result"]=="success" for v in checks),"expected_error_calls":sum(v["result"]=="expected error" for v in checks),
         "immutable_fixture_files":len(before),"tool_names":sorted(names),"cue_cases":len(cases),"only_submitted_human_text_can_trigger_cue":True,
         "direct_and_deferred_wrapper_workspace_binding_checked":True,"valid_wrong_tool_and_expired_ticket_cases_checked":True,
         "model_inference":False,"routing_cases":[{"message":p,"expected":v} for p,v in cases]}
    save(CAT/"cpu-checks.json",out);print("CPU tests:",out["tools_exercised"],"tools;",out["successful_tool_calls"],"success receipts;",out["expected_error_calls"],"expected errors;",len(cases),"prompt cases.")
if __name__=="__main__":main()
