"""A local stdio MCP server for reading and creating plain-text notebook entries."""
from pathlib import Path
import argparse
import json
import os
import re
import sys
import tempfile

MAX_BYTES = 128 * 1024

def schema(name, description, properties, required):
    return {"name":name,"description":description,"inputSchema":{"type":"object","properties":properties,"required":required,"additionalProperties":False}}

TOOLS = [
    schema("search_notes","Search the local notes by words, file name, or an exact record identifier. Returns matching names and excerpts. An empty query lists the notes.",
           {"query":{"type":"string"}},["query"]),
    schema("read_note","Read a local text note by its exact file name. Use start_line to continue a long note.",
           {"name":{"type":"string"},"start_line":{"type":"integer","minimum":1}},["name"]),
    schema("save_note","Create a new .md or .txt note in this notebook. It fails if the name is already taken. Use when the user wants a written artifact.",
           {"name":{"type":"string"},"text":{"type":"string"}},["name","text"]),
    schema("linked_records","In a local text file containing rows such as [REQ-123], find seed names or identifiers and follow shared record IDs in either direction. Use for cross-referencing orders, amendments, inventories or tickets. Returns supporting rows in document order.",
           {"name":{"type":"string"},"seeds":{"type":"array","items":{"type":"string"},"minItems":1,"maxItems":10},"hops":{"type":"integer","minimum":0,"maximum":8}},["name","seeds"])
]

class Notebook:
    def __init__(self, folder):
        self.root=Path(folder).resolve(strict=True)
        if not self.root.is_dir():raise ValueError("Notebook needs a directory")
    def file(self, name):
        if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _.-]{0,94}\.(?:md|txt)",name,re.I):
            raise ValueError("Use a plain .md or .txt file name")
        if name.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(10)),*(f"LPT{i}" for i in range(10))}:
            raise ValueError("Reserved file name")
        p=self.root/name
        if p.is_symlink() or p.resolve().parent!=self.root:
            raise ValueError("Use an ordinary note in this notebook")
        if p.exists():
            s=p.stat(follow_symlinks=False)
            if not p.is_file() or s.st_nlink!=1 or getattr(s,"st_file_attributes",0)&0x400:
                raise ValueError("Use an ordinary notebook file")
        return p
    def content(self,p):
        if p.stat().st_size>MAX_BYTES:raise ValueError("Note exceeds 128 KiB")
        return p.read_text(encoding="utf-8-sig")
    def call(self, name, args):
        if name=="search_notes":
            query=args["query"]
            if not isinstance(query,str) or len(query)>300:raise ValueError("Query must fit in 300 characters")
            words=re.findall(r"[\w-]+",query.casefold())
            matches=[]
            for p in sorted(self.root.iterdir()):
                try:
                    p=self.file(p.name)
                    if MAX_BYTES<p.stat().st_size<=4*1024**2:
                        if not words or any(w in p.name.casefold() for w in words):
                            matches.append((1,p.name,0,"Large local text file. For labeled records, use linked_records."))
                        continue
                    body=self.content(p)
                except (OSError,UnicodeError,ValueError):continue
                candidates=body.splitlines() or [""]
                def rank(line):
                    source=(p.name+" "+line).casefold()
                    return sum(w in source for w in words) + (3 if query and query.casefold() in source else 0)
                idx,line=max(enumerate(candidates,1),key=lambda pair:rank(pair[1]))
                score=rank(line)
                if score or not words:matches.append((score,p.name,idx,line[:220]))
            matches.sort(key=lambda x:(-x[0],x[1]))
            return {"matches":[{"name":f,"line":i,"excerpt":t} for _,f,i,t in matches[:10]]}
        if name=="read_note":
            p=self.file(args["name"]);lines=self.content(p).splitlines()
            start=max(1,int(args.get("start_line",1)))
            chosen=[];size=0
            for line in lines[start-1:start+69]:
                line=line[:4000]
                if size+len(line)>12000:break
                chosen.append(line);size+=len(line)+1
            return {"name":p.name,"start_line":start,"lines":chosen,"more":start-1+len(chosen)<len(lines)}
        if name=="linked_records":
            p=self.file(args["name"])
            if p.stat().st_size>4*1024**2:raise ValueError("Record file exceeds 4 MiB")
            seeds=args["seeds"];hops=int(args.get("hops",6))
            if not isinstance(seeds,list) or not 1<=len(seeds)<=10 or any(not isinstance(s,str) or not s.strip() or len(s)>100 for s in seeds) or not 0<=hops<=8:
                raise ValueError("Supply 1–10 nonempty seed terms and 0–8 hops")
            marker=r"[A-Za-z][A-Za-z0-9_]*-\d+[A-Za-z0-9_-]*"
            rows=[line for line in p.read_text(encoding="utf-8-sig").splitlines() if re.match(r"^\["+marker+r"\]",line)]
            seek=re.compile(r"(?<![\w-])(?:"+"|".join(re.escape(s.strip()) for s in seeds)+r")(?![\w-])",re.I)
            ids=[set(re.findall(r"\b"+marker+r"\b",r.upper())) for r in rows]
            picked={i for i,r in enumerate(rows) if seek.search(r)}
            for _ in range(hops):
                keys={key for i in picked for key in ids[i]}
                expanded={i for i,refs in enumerate(ids) if refs&keys}
                if expanded<=picked:break
                picked.update(expanded)
            out=[];size=0
            for i in sorted(picked):
                if len(out)==80 or size+len(rows[i])>32000:break
                out.append(rows[i]);size+=len(rows[i])+1
            return {"name":p.name,"records_in_file":len(rows),"matched":len(picked),"truncated":len(out)<len(picked),"records":out}
        if name=="save_note":
            p=self.file(args["name"]);text=args["text"]
            if not isinstance(text,str) or not text.strip() or len(text.encode("utf-8"))>MAX_BYTES:raise ValueError("Supply 1 to 128 KiB of note text")
            temp=None
            try:
                with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",newline="\n",suffix=".tmp",dir=self.root,delete=False) as f:
                    temp=Path(f.name)
                    f.write(text)
                os.link(temp,p)
            finally:
                if temp is not None:temp.unlink(missing_ok=True)
            return {"saved":p.name,"bytes":p.stat().st_size}
        raise ValueError("Unknown tool")

def serve_mcp(server_name, tool_specs, dispatch):
    # Desktop can pool stdio servers across chats. A process cwd pins that
    # directory on Windows, even after a chat has detached.
    os.chdir(Path(__file__).resolve().parent)
    for raw in sys.stdin.buffer:
        rpc=None
        try:
            rpc=json.loads(raw);method=rpc.get("method");params=rpc.get("params") or {}
            if "id" not in rpc:continue
            if method=="initialize":out={"protocolVersion":params.get("protocolVersion","2024-11-05"),"capabilities":{"tools":{}},"serverInfo":{"name":server_name,"version":"1.0"}}
            elif method=="tools/list":out={"tools":tool_specs}
            elif method=="ping":out={}
            elif method=="tools/call":
                try:
                    value=dispatch(params.get("name"),params.get("arguments") or {})
                    out={"content":[{"type":"text","text":json.dumps(value,ensure_ascii=False)}],"isError":False}
                except (OSError,ValueError,KeyError,TypeError) as exc:
                    out={"content":[{"type":"text","text":str(exc)}],"isError":True}
            else:raise ValueError("Method not found")
            reply={"jsonrpc":"2.0","id":rpc["id"],"result":out}
        except (TypeError,ValueError,KeyError) as exc:
            reply={"jsonrpc":"2.0","id":rpc.get("id") if isinstance(rpc,dict) else None,"error":{"code":-32602,"message":str(exc)}}
        sys.stdout.buffer.write((json.dumps(reply,ensure_ascii=True)+"\n").encode("utf-8"));sys.stdout.buffer.flush()

def main():
    p=argparse.ArgumentParser();p.add_argument("--directory",required=True);a=p.parse_args()
    book=Notebook(a.directory)
    serve_mcp("local-notes",TOOLS,book.call)

if __name__=="__main__":
    main()
