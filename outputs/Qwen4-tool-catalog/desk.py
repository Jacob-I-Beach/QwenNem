"""Staged Qwen Desktop MCP for documents, tables, comparisons, units and time."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
import time
import uuid
import zipfile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE/"support.zip"),str(HERE.parent/"Qwen4-local/tools")]
from desk_compare import change_preview,json_diff,pointer_value,python_outline,text_diff
from desk_files import document_op,integer,load,pdf_page
from desk_quantities import UNITS,convert,elapsed,semver,tz_convert,working_days
from desk_tables import compare_keys,table_op,workbook
import workbench
from local_notes import schema,serve_mcp

PREFIX="mcp__local_desk__"
S={"type":"string"}
ARRAY={"type":"array","items":S}
PATH={"type":"string","description":"Path relative to the current workspace."}
TICKET={"type":"string","description":"Workspace context supplied by Desktop. Omit."}
def count(low,high):return {"type":"integer","minimum":low,"maximum":high}
def options(*values):return {"type":"string","enum":list(values)}
def spec(group,name,desc,props,required,paths=()):
    p={**{n:PATH for n in paths},**props}
    if paths:p["scope_ticket"]=TICKET
    descriptor=schema(name,desc,p,[*paths,*required]);descriptor["annotations"]={"readOnlyHint":True}
    return group,descriptor,paths
DEFS=[
    spec("Tables","inspect_table","Inspect CSV/TSV headers, row count and a few sample rows.",{"limit":count(1,15)},[],("path",)),
    spec("Tables","filter_rows","Find CSV/TSV rows with an exact column value, returning selected columns and match count.",{"column":S,"equals":S,"columns":ARRAY,"limit":count(1,25)},["column","equals"],("path",)),
    spec("Tables","summarize_column","Calculate counts, totals, means, minima or maxima from a CSV/TSV table, optionally by group. Reports blank cells.",{"column":S,"group_by":S,"operation":options("count","sum","mean","min","max")},["operation"],("path",)),
    spec("Tables","compare_table_keys","Reconcile key columns across two CSV/TSV files. Count shared, missing and duplicate keys.",{"left_column":S,"right_column":S},["left_column","right_column"],("left","right")),
    spec("Workbooks","list_worksheets","List sheets and stored dimensions in an XLSX workbook.",{},[],("path",)),
    spec("Workbooks","read_cells","Read a named range of up to 200 XLSX cells. Returns formulas as written and identifies the workbook by hash.",{"sheet":S,"range":S},["sheet","range"],("path",)),
    spec("Documents","document_outline","Locate Markdown headings or Word DOCX paragraph headings. Returns stable line or paragraph numbers.",{},[],("path",)),
    spec("Documents","document_excerpt","Read a bounded passage of a TXT, Markdown or Word DOCX document with exact line or paragraph locations.",{"start":count(1,10000000),"count":count(1,40)},[],("path",)),
    spec("Documents","verify_quote","Find a case-sensitive literal quote in TXT, Markdown or DOCX and return its source location and hash.",{"quote":S},["quote"],("path",)),
    spec("Documents","pdf_page_text","Extract text from one PDF page with its page number and document hash. Reports when the page has no text layer.",{"page":count(1,100000)},["page"],("path",)),
    spec("Project files","diff_text","Compare two UTF-8 text files with a bounded unified line diff and both file hashes.",{"context":count(0,6)},[],("left","right")),
    spec("Project files","preview_text_change","Dry-run one literal text replacement. Return match count and first affected line before deciding whether to edit.",{"old":S,"new":S},["old","new"],("path",)),
    spec("Structured data","json_lookup","Read an exact case-sensitive JSON Pointer, including escaped property names and array indices.",{"pointer":S},["pointer"],("path",)),
    spec("Structured data","json_changes","Compare JSON documents by structure and return changed property or array paths.",{"limit":count(1,40)},[],("left","right")),
    spec("Code navigation","python_outline","Locate Python classes, functions and methods with their qualified names and source lines. Parses syntax without importing a module.",{},[],("path",)),
    spec("Quantities","convert_units","Convert compatible measurement units, including Fahrenheit/Celsius, decimal/binary storage, length, time and speed.",{"value":S,"from_unit":options(*UNITS),"to_unit":options(*UNITS)},["value","from_unit","to_unit"]),
    spec("Time","convert_timezone","Convert a timestamp with an explicit UTC offset to an IANA time zone, including its daylight-saving offset.",{"timestamp":S,"zone":S},["timestamp","zone"]),
    spec("Time","elapsed_time","Calculate signed elapsed time between two ISO timestamps with explicit UTC offsets.",{"start":S,"end":S},["start","end"]),
    spec("Time","business_days","Count calendar days and Monday–Friday business days over a start-inclusive, end-exclusive interval. Supply holidays explicitly.",{"start_date":S,"end_date":S,"holidays":ARRAY},["start_date","end_date"]),
    spec("Versions","compare_versions","Compare two supplied semantic version strings. Calculates precedence; release availability requires a source.",{"left":S,"right":S},["left","right"]),
]
BY_NAME={s["name"]:(s,paths) for _,s,paths in DEFS}
TOOLS=[s for _,s,_ in DEFS]
PURE={"convert_units":convert,"convert_timezone":tz_convert,"elapsed_time":elapsed,"business_days":working_days,"compare_versions":semver}

def bind(event):
    if event.get("hook_event_name")!="PreToolUse":return {}
    name=event.get("tool_name","");original=event.get("tool_input") or {};args=original
    wrapper=name=="tool_call"
    if wrapper:
        name=original.get("name","");args=original.get("arguments")
    if not isinstance(name,str) or not name.startswith(PREFIX) or not isinstance(args,dict):return {}
    tool=name[len(PREFIX):]
    if tool not in BY_NAME or not BY_NAME[tool][1]:return {}
    cwd=event.get("cwd")
    if not isinstance(cwd,str) or not Path(cwd).is_absolute() or not Path(cwd).is_dir():return {}
    key=uuid.uuid4().hex;now=time.time()
    with closing(sqlite3.connect(workbench.scope_db(),timeout=3)) as db,db:
        db.execute("CREATE TABLE IF NOT EXISTS roots (ticket TEXT PRIMARY KEY, tool TEXT NOT NULL, cwd TEXT NOT NULL, born REAL NOT NULL)")
        db.execute("DELETE FROM roots WHERE born<?",(now-900,))
        db.execute("INSERT INTO roots VALUES (?,?,?,?)",(key,PREFIX+tool,cwd,now))
    new={**args,"scope_ticket":key}
    if wrapper:new={**original,"arguments":new}
    return {"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":new}}

def call(name,a):
    if name not in BY_NAME:raise ValueError("Unknown local desk tool.")
    if name in PURE:return PURE[name](a)
    root=workbench.bound_root(PREFIX+name,a.get("scope_ticket"))
    sources=[load(root,a[k]) for k in BY_NAME[name][1]]
    try:
        if name in ("inspect_table","filter_rows","summarize_column"):out=table_op(name,sources[0],a)
        elif name=="compare_table_keys":out=compare_keys(*sources,a)
        elif name in ("list_worksheets","read_cells"):out=workbook(name,sources[0],a)
        elif name in ("document_outline","document_excerpt","verify_quote"):out=document_op(name,sources[0],a)
        elif name=="pdf_page_text":out=pdf_page(sources[0],a)
        elif name=="diff_text":out=text_diff(*sources,a.get("context",2))
        elif name=="preview_text_change":out=change_preview(sources[0],a)
        elif name=="json_lookup":out=pointer_value(sources[0],a["pointer"])
        elif name=="json_changes":out=json_diff(*sources,a.get("limit",15))
        elif name=="python_outline":out=python_outline(sources[0])
        else:raise ValueError("Unknown file operation.")
    except (RecursionError,zipfile.BadZipFile,OverflowError) as e:raise ValueError("The document exceeds this reader's supported structure.") from e
    if len(json.dumps(out,ensure_ascii=False).encode("utf8"))>18_000:
        return {"status":"result_too_large","sources":[s.info() for s in sources],"detail":"Choose fewer rows, columns, cells or differences for this read."}
    return out

if __name__=="__main__":
    if sys.argv[1:]==["--bind"]:print(json.dumps(bind(json.load(sys.stdin.buffer))))
    else:serve_mcp("local_desk",TOOLS,call)
