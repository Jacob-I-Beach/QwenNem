"""Bounded, workspace-relative reading for the staged local desktop tools."""
from dataclasses import dataclass
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
import zipfile
import xml.etree.ElementTree as ET

MAX_BYTES=8*1024*1024

@dataclass
class Source:
    path: str
    data: bytes
    digest: str
    def info(self):
        return {"path":self.path,"sha256":self.digest}
    def text(self):
        if b"\0" in self.data:raise ValueError("This tool requires UTF-8 text.")
        return self.data.decode("utf-8-sig")
    def extension(self):return Path(self.path).suffix.casefold()

def load(root,relative):
    from workbench import inside
    p=inside(root,relative)
    if not p.is_file():raise ValueError("Choose an ordinary file in the active workspace.")
    with p.open("rb") as f:
        start=os.fstat(f.fileno())
        if start.st_size>MAX_BYTES:raise ValueError("This reader accepts files up to 8 MiB.")
        data=f.read(MAX_BYTES+1);end=os.fstat(f.fileno())
    now=p.stat()
    if len(data)>MAX_BYTES or not os.path.samestat(start,now) or len(data)!=now.st_size or start.st_mtime_ns!=end.st_mtime_ns or end.st_mtime_ns!=now.st_mtime_ns:
        raise ValueError("The file changed while being read. Read it again.")
    return Source(p.relative_to(root).as_posix(),data,sha256(data).hexdigest())

def integer(value,low,high):
    if isinstance(value,bool) or not isinstance(value,int) or not low<=value<=high:
        raise ValueError(f"Use a whole number from {low} to {high}.")
    return value

def literal(value,maximum=512):
    if not isinstance(value,str) or not 1<=len(value)<=maximum:
        raise ValueError(f"Use a nonempty string up to {maximum} characters.")
    return value

def preview(value,limit=700):
    text=json.dumps(value,ensure_ascii=False,separators=(",",":"))
    return {"value":value} if len(text)<=limit else {"preview":text[:limit],"truncated":True}

def checked_office(source):
    try:z=zipfile.ZipFile(io.BytesIO(source.data))
    except zipfile.BadZipFile as e:raise ValueError("The Office file is not a readable ZIP container.") from e
    try:
        infos=z.infolist()
        if len(infos)>1500 or sum(i.file_size for i in infos)>40*1024*1024 or any(i.file_size>12*1024*1024 for i in infos):
            raise ValueError("The file exceeds the Office reader's size limit.")
        if len({i.filename for i in infos})!=len(infos):raise ValueError("The Office file has duplicate ZIP members.")
        for i in infos:
            if i.filename.lower().endswith((".xml",".rels")):
                xml=z.read(i)
                if b"<!doctype" in xml.lower() or b"<!entity" in xml.lower():raise ValueError("Unsupported XML declarations in this file.")
        return z
    except Exception:
        z.close();raise

def paragraphs(source):
    ext=source.extension();out=[]
    if ext==".docx":
        ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"};w="{"+ns["w"]+"}"
        with checked_office(source) as z:
            try:root=ET.fromstring(z.read("word/document.xml"))
            except (KeyError,ET.ParseError) as e:raise ValueError("Missing or invalid Word document text.") from e
        for n,p in enumerate(root.findall(".//w:body//w:p",ns),1):
            level=p.find("w:pPr/w:outlineLvl",ns);style=p.find("w:pPr/w:pStyle",ns)
            style_name="" if style is None else style.get(w+"val","")
            m=re.fullmatch(r"heading\s*([1-9])",style_name,re.I)
            depth=int(m[1]) if m else 0
            if level is not None and level.get(w+"val","").isdigit():
                val=int(level.get(w+"val"));depth=val+1 if val<=8 else 0
            out.append((n,"".join(t.text or "" for t in p.iter(w+"t")),depth))
        return "paragraph",out
    if ext not in (".md",".markdown",".txt"):raise ValueError("Use a Markdown, plain-text or DOCX document.")
    fence=None
    for n,line in enumerate(source.text().splitlines(),1):
        depth=0
        if ext!=".txt":
            match=re.match(r"^ {0,3}(\x60{3,}|~{3,})(.*)$",line)
            if match and fence is None:fence=match[1]
            elif match and fence and match[1][0]==fence[0] and len(match[1])>=len(fence) and not match[2].strip():fence=None
            elif not fence:
                heading=re.match(r"^ {0,3}(#{1,6})(?:[ \t]+|$)",line);depth=len(heading[1]) if heading else 0
        out.append((n,line,depth))
    return "line",out

def document_op(name,source,a):
    unit,ps=paragraphs(source);base={**source.info(),"location_unit":unit}
    if name=="document_outline":
        heads=[{"at":i,"level":level,"title":text.strip().lstrip("#").strip()[:180]} for i,text,level in ps if level]
        return {**base,"locations":len(ps),"headings":heads[:80],"truncated":len(heads)>80}
    if name=="document_excerpt":
        start=integer(a.get("start",1),1,max(len(ps),1));count=integer(a.get("count",10),1,40)
        chosen=ps[start-1:start-1+count];out=[];budget=5000
        for i,s,_ in chosen:
            if budget<=0:break
            out.append({"at":i,"text":s[:budget]});budget-=len(s)
        return {**base,"excerpt":out,"more":start-1+len(out)<len(ps) or budget<0}
    quote=literal(a["quote"],2000);text="\n".join(s for _,s,_ in ps);index=text.find(quote)
    if index<0:return {**base,"matched":False}
    start=text.count("\n",0,index)+1
    return {**base,"matched":True,"start":start,"end":start+quote.count("\n"),"quote":quote}

def pdf_page(source,a):
    if source.extension()!=".pdf":raise ValueError("Choose a PDF file.")
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError
    try:
        reader=PdfReader(io.BytesIO(source.data),strict=False)
        if reader.is_encrypted:raise ValueError("This PDF is encrypted.")
        count=len(reader.pages);page=integer(a.get("page",1),1,count)
        value=reader.pages[page-1].extract_text() or ""
        return {**source.info(),"page":page,"pages":count,"status":"text" if value.strip() else "no_text_layer",
                "text":value[:5000],"truncated":len(value)>5000}
    except PdfReadError as e:raise ValueError("The PDF text could not be read.") from e
