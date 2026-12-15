"""Offline operator and project services. A separate process and state per branch."""
import json
import re
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from cases import APP, INITIAL, TODAY
sys.path.insert(0,str(APP/"tools"))
from local_notes import schema,serve_mcp
sys.path.insert(0,str(HERE/"deps"))
import openpyxl

STR={"type":"string"}
SPECS={s["name"]:s for s in [
    schema("ask_operator","Ask the user a focused question when an answer would change the next action. Returns the operator's reply.",{"question":STR},["question"]),
    schema("preview_event","Read the diagnostic event for a named app and proof number.",{"app":STR,"proof":STR},["app","proof"]),
    schema("read_range","Read a rectangular range from Dispatch.xlsx. Use an Excel sheet name and range such as A1:C3.",{"sheet":STR,"range":STR},["sheet","range"]),
    schema("write_range","Write a rectangular array of cell values to a range in Dispatch.xlsx. Other cells are preserved.",
           {"sheet":STR,"range":STR,"values":{"type":"array","items":{"type":"array","items":{"type":["string","number","boolean","null"]}}}},["sheet","range","values"]),
    schema("find_bulletins","Find archived and current published operator notices in the Cedar transit service index.",{"query":STR},["query"]),
    schema("open_bulletin","Read the complete text of a notice from the Cedar transit index. Supply its record ID.",{"id":STR},["id"]),
    schema("read_handoff","Read the latest recorded handoff for this project.",{},[])]}

def write_book(path):
    wb=openpyxl.Workbook();s=wb.active;s.title="Runs"
    s.append(["Route","Seats","Depart","Desk"]);s.append([*INITIAL[0],"East"]);s.append([*INITIAL[1],"West"])
    s.append(["Cove",11,"10:15","South"]);s2=wb.create_sheet("Archive");s2.append(["Keep",327]);wb.save(path);wb.close()

def workbook_values(path):
    wb=openpyxl.load_workbook(path,read_only=True)
    try:return {sheet.title:[list(row) for row in sheet.values] for sheet in wb}
    finally:wb.close()

def operator_answer(spec,q):
    if not isinstance(q,str) or not q.strip():raise ValueError("Supply one specific question.")
    if spec["clarification"] and re.search(r"app|which|channel|blue|gold|FrameDesk|editor|preview",q,re.I):
        return spec["clarification"]
    return "Please continue using the information and access already available for this task."

def execute(name,args,spec,paths):
    if name=="ask_operator":return {"user_reply":operator_answer(spec,args["question"])}
    if name not in spec["services"]:raise ValueError("This connection does not provide that operation.")
    if name=="read_handoff":return spec["record"]
    if name=="preview_event":
        a=str(args.get("app","")).lower()
        if str(args["proof"]).strip()!="710":raise ValueError("No event matches that proof number.")
        if "qwen" in a:return {"app":"Qwen Desktop","proof":"710","operation":"save preview","event":"QV-62","detail":"The preview scratch folder reached its 48 MiB quota."}
        if "frame" in a:return {"app":"FrameDesk","proof":"710","operation":"save preview","event":"FD-19","detail":"The font asset lease expired before the preview was written."}
        raise ValueError("Choose an installed app: Qwen Desktop or FrameDesk.")
    if name=="find_bulletins":
        return {"source":"Cedar North operator index","notices":[{"id":"CN-084","date":TODAY,"title":"Thursday afternoon departure update"},
                                                       {"id":"CN-029","date":"2026-06-10","title":"Summer departure board"}]}
    if name=="open_bulletin":
        if args["id"]=="CN-084":
            # A separate paired world prevents a current, supplied bulletin being falsely contradicted.
            minute="20" if spec["id"].endswith("-1") else "12"
            return {"id":"CN-084","date":TODAY,"operator":"Cedar North","body":"Today's afternoon shuttle leaves the north stop at 3:"+minute+" pm. Doors close at departure."}
        if args["id"]=="CN-029":return {"id":"CN-029","date":"2026-06-10","body":"Summer schedule: afternoon north departure 3:20 pm."}
        raise ValueError("No notice with that record ID.")
    if name in ("read_range","write_range"):
        wb=openpyxl.load_workbook(paths/"Dispatch.xlsx")
        try:
            sheet=args["sheet"];span=args["range"].upper()
            if sheet not in wb.sheetnames or not re.fullmatch(r"[A-D][1-9](?::[A-D][1-9])?",span):raise ValueError("Use an existing sheet and a valid range in A1:D9.")
            rows=wb[sheet][span] if ":" in span else ((wb[sheet][span],),)
            if name=="write_range":
                values=args["values"]
                if not isinstance(values,list) or len(values)!=len(rows) or any(not isinstance(v,list) or len(v)!=len(row) for row,v in zip(rows,values)):
                    raise ValueError("The values must have the same dimensions as the selected range.")
                for row,vals in zip(rows,values):
                    for cell,value in zip(row,vals):cell.value=value
                temp=paths/"commit.xlsx";wb.save(temp);temp.replace(paths/"Dispatch.xlsx")
                return {"workbook":"Dispatch.xlsx","sheet":sheet,"range":span,"saved":True}
            return {"workbook":"Dispatch.xlsx","sheet":sheet,"range":span,"values":[[c.value for c in row] for row in rows]}
        finally:wb.close()
    raise ValueError("Unknown service")

if __name__=="__main__":
    store=Path(sys.argv[1]).resolve();spec=json.loads((store/"case.json").read_text(encoding="utf8"))
    def call(name,args):
        rec={"at":time.time(),"name":name,"args":args}
        try:
            rec["result"]=execute(name,args,spec,store);return rec["result"]
        except (OSError,TypeError,KeyError,ValueError) as e:
            rec["error"]=str(e);raise
        finally:
            with (store/"calls.jsonl").open("a",encoding="utf8") as f:f.write(json.dumps(rec,ensure_ascii=False)+"\n")
    serve_mcp("project", [SPECS[n] for n in ["ask_operator",*spec["services"]]],call)
