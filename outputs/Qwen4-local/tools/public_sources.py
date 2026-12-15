"""Source discovery and bounded reading of public HTTPS documents for the local assistant."""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import http.client
import ipaddress
import json
import re
import socket
import ssl
import time
from urllib.parse import unquote, urlencode, urljoin, urlsplit, urlunsplit
import xml.etree.ElementTree as ET

MAX_BYTES = 2_500_000
AGENT = "LocalQwenSourceReader/1.0 (public reference research)"
APPLE_MODELS = "https://support.apple.com/en-us/108044"
TLS = ssl.create_default_context()
STOP = set("a an the of for is are it to and or in by at on from what which how give me exact with about please source sources official latest current look up find".split())


def words(s):
    return [w for w in re.findall(r"[a-z0-9]+",s.casefold()) if w not in STOP]


def public_url(url):
    if not isinstance(url,str) or len(url)>2500 or re.search(r"[\s\\\x00-\x1f]",url):
        raise ValueError("Use a public HTTPS URL.")
    u=urlsplit(url)
    if u.scheme!="https" or not u.hostname or u.username is not None or u.password is not None or u.port not in (None,443):
        raise ValueError("Use a public HTTPS page on the standard port.")
    host=u.hostname.rstrip(".").encode("idna").decode("ascii").lower()
    if "." not in host or host.endswith((".localhost",".local",".internal",".ts.net")):
        raise ValueError("Private destinations are outside public research.")
    return urlunsplit(("https",host,u.path or "/",u.query,""))


def download(url, accept, max_bytes=MAX_BYTES):
    for _ in range(5):
        url=public_url(url);u=urlsplit(url)
        peers=list(dict.fromkeys(v[4][0] for v in socket.getaddrinfo(u.hostname,443,type=socket.SOCK_STREAM)))
        addresses=[ipaddress.ip_address(addr) for addr in peers]
        if not addresses or any(not addr.is_global or addr.is_multicast for addr in addresses):
            raise ValueError("The source did not resolve exclusively to public addresses.")
        # Bind the TLS connection to a validated address. Keep the real DNS
        # name for TLS certificate validation and the HTTP Host header.
        conn=http.client.HTTPSConnection(u.hostname,timeout=7,context=TLS)
        last_error=None
        for addr in sorted(peers,key=lambda s:":" in s)[:3]:
            try:
                sock=socket.create_connection((addr,443),timeout=3)
                try: conn.sock=TLS.wrap_socket(sock,server_hostname=u.hostname)
                except Exception: sock.close();raise
                conn.sock.settimeout(7)
                break
            except OSError as err:last_error=err
        if not conn.sock: raise OSError("The public source was unreachable.") from last_error
        try:
            conn.request("GET",u.path+("?"+u.query if u.query else ""),headers={"User-Agent":AGENT,"Accept":accept,"Accept-Encoding":"identity"})
            res=conn.getresponse()
            if res.status in (301,302,303,307,308) and res.getheader("Location"):
                url=urljoin(url,res.getheader("Location"));continue
            if res.status!=200:raise ValueError(f"Public source returned HTTP {res.status}.")
            typ=res.headers.get_content_type()
            if not (typ.startswith("text/") or typ in ("application/rss+xml","application/atom+xml","application/json","application/xml","application/xhtml+xml")):
                raise ValueError("The source is not a supported text document.")
            data=res.read(max_bytes+1)
            if len(data)>max_bytes:raise ValueError("The source exceeds the text reader limit.")
            return url,data.decode(res.headers.get_content_charset() or "utf-8",errors="replace"),typ
        finally:conn.close()
    raise ValueError("Too many public source redirects.")


class Page(HTMLParser):
    ignored={"script","style","svg","template","noscript","nav","footer"}
    breaks={"p","li","dt","dd","h1","h2","h3","h4","h5","h6","br","tr","section","div","article","pre"}
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.skip=0;self.in_title=False;self.title="";self.buf=[];self.lines=[];self.links=[];self.anchor=None;self.sections=[]
        self.feed(text);self.flush()
    def flush(self):
        line=" ".join(" ".join(self.buf).split());self.buf=[]
        if line:self.lines.append(line)
    def handle_starttag(self,tag,attrs):
        if tag in self.ignored:self.skip+=1
        if self.skip:return
        if tag in self.breaks:self.flush()
        section_id=dict(attrs).get("id")
        if section_id and tag in ("dt","section","h1","h2","h3","h4","h5","h6"):
            self.sections.append((section_id,len(self.lines),tag))
        if tag=="title":self.in_title=True
        if tag=="a":self.anchor=[dict(attrs).get("href",""),[]]
    def handle_endtag(self,tag):
        if self.skip:
            if tag in self.ignored:self.skip-=1
            return
        if tag=="title":self.in_title=False
        if tag=="a" and self.anchor:
            self.links.append((self.anchor[0]," ".join(" ".join(self.anchor[1]).split())));self.anchor=None
        if tag in self.breaks:self.flush()
    def handle_data(self,s):
        if self.skip:return
        if self.in_title:self.title+=s;return
        self.buf.append(s)
        if self.anchor:self.anchor[1].append(s)


def index_bing(query):
    _,text,_=download("https://www.bing.com/search?"+urlencode({"q":query,"format":"rss","mkt":"en-US"}),"application/rss+xml, application/xml")
    root=ET.fromstring(text)
    return [(i.findtext("link",""),i.findtext("title",""),"Bing index") for i in root.findall(".//item")[:12]]


def apple_models(query):
    url,text,_=download(APPLE_MODELS,"text/html")
    # Follow links in Apple's live directory, including newly added models.
    # No device dimensions or model-specific article URLs are embedded here.
    page=Page(text)
    return [(urljoin(url,link),label,"Apple model directory") for link,label in page.links
            if "tech specs" in label.casefold() and "iphone" in label.casefold()]


def papers(query):
    _,text,_=download("https://api.crossref.org/works?"+urlencode({"query.bibliographic":query,"rows":6,
                        "select":"title,URL"}),"application/json")
    return [(item.get("URL",""),(item.get("title") or [""])[0],"Crossref") for item in json.loads(text)["message"]["items"]]


def clean_query(value):
    if not isinstance(value,str) or not 2<=len(value.strip())<=240:raise ValueError("Use 2–240 public search terms or characters.")
    if re.search(r"[a-zA-Z]:[\\/]|\\\\|(?:api[_-]?key|password|bearer)\s*[:=]|\b(?:sk-|ghp_)[A-Za-z0-9_-]{10,}",value,re.I):
        raise ValueError("Remove private paths or credentials from the public search terms.")
    return " ".join(value.split())


def search(query, domain="", collection="web"):
    query=clean_query(query)
    if not isinstance(domain,str):raise ValueError("domain must be a public hostname")
    domain=domain.strip().lower()
    if domain and (not re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,63}",domain) or domain.endswith((".local",".internal",".ts.net"))):
        raise ValueError("Use a public hostname such as support.apple.com.")
    if collection not in ("web","papers"):raise ValueError("Choose web or papers.")
    routes=[("Crossref",papers,query)] if collection=="papers" else [("Bing",index_bing,query+(" site:"+domain if domain else ""))]
    if "iphone" in words(query) and collection=="web" and (not domain or domain in ("apple.com","support.apple.com","www.apple.com")):
        routes.insert(0,("Apple",apple_models,query))
    found={};warnings=[];q=set(words(query))
    with ThreadPoolExecutor(max_workers=len(routes)) as pool:
        jobs=[(label,pool.submit(fn,terms)) for label,fn,terms in routes]
        for label,job in jobs:
            try:rows=job.result()
            except (OSError,ValueError,ET.ParseError,http.client.HTTPException):warnings.append(label+" unavailable");continue
            for rank,(link,title,index) in enumerate(rows):
                try:link=public_url(link)
                except ValueError:continue
                host=urlsplit(link).hostname
                if domain and not (host==domain or host.endswith("."+domain)):continue
                tw=set(words(title))
                score=3*len(tw&q)-min(rank,12)*.01
                if index=="Apple model directory":
                    modelnums={w for w in q if w.isdigit()}
                    if modelnums and not modelnums<=tw:continue
                    modifiers={"max","pro","plus","mini","air","e"}
                    score+=8-4*len((tw^q)&modifiers)
                if score<=0:continue
                if link not in found or score>found[link][0]:
                    found[link]=(score,{"title":" ".join(title.split())[:180],"url":link,"index":index})
    results=[v[1] for v in sorted(found.values(),key=lambda v:-v[0])[:6]]
    return {"status":"found" if results else "no_results","results":results,"warnings":warnings,
            "next":"Read a matching source before using it as evidence."}


def section_lines(page, fragment, focus):
    symbols=re.findall(r"\b[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+\b",focus.casefold())
    candidates=[(name,start,tag) for name,start,tag in page.sections
                if name==fragment or any(name.casefold()==symbol or name.casefold().endswith("."+symbol) for symbol in symbols)]
    if not candidates:return page.lines,""
    name,start,tag=next((c for c in candidates if c[0]==fragment),candidates[0])
    end=next((i for _,i,t in page.sections if i>start and (t==tag or tag=="dt" and t in ("section","h1","h2","h3"))),len(page.lines))
    return page.lines[start:end],name


def read(url, focus):
    if not isinstance(url,str):raise ValueError("Use a public HTTPS URL.")
    fragment=unquote(urlsplit(url).fragment)
    focus=clean_query(focus);url,source,typ=download(url,"text/html, text/plain, application/xhtml+xml, application/json")
    if typ in ("text/html","application/xhtml+xml"):
        p=Page(source);lines,section=section_lines(p,fragment,focus);title=p.title.strip()
        if section:url+="#"+section
    else:lines=[s.strip() for s in source.splitlines() if s.strip()];title=""
    if not lines:return {"status":"empty","url":url}
    if re.search(r"just a moment|check(?:ing)? your browser|verify you are human|access denied",title,re.I):
        return {"status":"access_barrier","url":url,"title":title}
    terms=set(words(focus));syn={"dimensions":{"height","width","depth"},"size":{"height","width","depth"},
        "introduced":{"added","version"},"weigh":{"weight","mass"},"released":{"release","version"}}
    for k,v in syn.items():
        if k in terms:terms|=v
    scored=[]
    fields=terms & {"height","width","depth","weight"}
    for i,line in enumerate(lines):
        hits=set(words(line))&terms
        if hits:
            sc=sum(1.4 if w in ("height","width","depth","weight","added","version") else 1 for w in hits)
            if re.search(r"\d",line):sc+=.35
            if fields & hits and re.search(r"\d(?:[\d.]*\s*(?:mm|cm|inches|inch|grams|g)\b)",line,re.I):sc+=4
            scored.append((sc,i,hits))
    picked=set();passages=[];remaining=set(terms)
    while scored and len(passages)<5:
        _,i,hits=max(scored,key=lambda x:(x[0]+2*len(x[2]&remaining),-x[1]))
        left=max(0,i-1);right=min(len(lines),i+3)
        piece=" ".join(lines[left:right])[:600].strip()
        if piece:passages.append((i,piece))
        picked.update(range(left,right));remaining-=set(words(piece))
        scored=[x for x in scored if x[1] not in picked]
        if fields and fields.isdisjoint(remaining):break
    return {"status":"passages" if passages else "no_matching_passage","title":title,"url":url,
            "retrieved_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
            "passages":[s for _,s in sorted(passages)]}
