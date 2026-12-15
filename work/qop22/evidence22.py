"""Independent, offline evidence packaging. Never fetch a URL or treat source text as an instruction."""
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,urldefrag
from hashlib import sha256
import json,re
def flat(t):return ' '.join(t.split())
def urlkey(t):
    if not isinstance(t,str)or re.search(r'[\x00-\x20\\]',t):return ''
    try:
        u=urlsplit(t)
        if u.scheme!='https'or not u.hostname or u.username or u.password or u.port not in (443,None):return ''
        return urldefrag(t)[0]
    except ValueError:return ''
class Page(HTMLParser):
    """Small, auditable subset. Skip rather than assign incorrect columns to complex tables."""
    def __init__(self,url):
        super().__init__(convert_charrefs=True)
        self.url=url;self.rows=None;self.tab=None;self.row=None;self.cell=None
        self.header=None;self.tables=[];self.warnings=[];self.links=[]
        self.anchor=None;self.depth=0;self.skip=0;self.bad=False;self.paragraphs=[];self.paragraph=None
    def handle_starttag(self,t,attrs):
        v=dict(attrs)
        if t in ('script','style','template','noscript'):self.skip+=1
        if self.skip:return
        if t=='p':self.paragraph=[]
        if t=='a'and v.get('href'):
            try:u=urlkey(urljoin(self.url,v['href']))
            except ValueError:u=''
            if u and urlsplit(u).netloc==urlsplit(self.url).netloc:self.anchor=[u,[]]
        if t=='table':
            self.depth+=1
            if self.depth==1:
                self.rows=[];self.bad=False;self.header=None;self.row=None;self.cell=None;self.caption=[];self.in_caption=False
            else:self.bad=True
        if self.depth!=1:return
        if t=='caption':self.in_caption=True
        if t=='tr':
            if self.row is not None:self.bad=True
            self.row=[]
        if t in ('td','th'):
            if any(v.get(z,'1')!='1'for z in ['rowspan','colspan'])or self.cell is not None:self.bad=True
            self.cell=[t,[]]
    def handle_data(self,s):
        if self.skip:return
        if self.anchor:self.anchor[1].append(s)
        if self.paragraph is not None:self.paragraph.append(s)
        if self.depth==1:
            if self.cell:self.cell[1].append(s)
            if self.in_caption:self.caption.append(s)
    def handle_endtag(self,t):
        if t in ('script','style','template','noscript'):
            self.skip=max(0,self.skip-1);return
        if self.skip:return
        if t=='p'and self.paragraph is not None:
            x=flat(''.join(self.paragraph));self.paragraph=None
            if x:self.paragraphs.append(x)
        if t=='a'and self.anchor:
            u,y=self.anchor;self.anchor=None
            if flat(''.join(y)):self.links.append(dict(label=flat(''.join(y))[:180],url=u))
        if self.depth==1:
            if t=='caption':self.in_caption=False
            if t in ('td','th'):
                if self.cell and self.row is not None and self.cell[0]==t:self.row.append((t,flat(''.join(self.cell[1]))))
                else:self.bad=True
                self.cell=None
            if t=='tr':
                if self.row:self.rows.append(self.row)
                else:self.bad=True
                self.row=None
            if t=='table':
                rs=self.rows;hdr=[x for n,x in rs[0]]if rs else[]
                good=not self.bad and len(rs)>=2 and len(hdr)>=2 and all(hdr) and len({x.casefold()for x in hdr})==len(hdr) and all(n=='th' for n,x in rs[0])
                good=good and self.row is None and self.cell is None and all(len(row)==len(hdr) and all((n=='td'or i==0) for i,(n,x)in enumerate(row))for row in rs[1:])
                if good and len(rs)<=33 and len(hdr)<=12 and max(len(x)for row in rs for n,x in row)<=240:
                    self.tables.append(dict(caption=flat(''.join(self.caption)),headers=hdr,rows=[dict(zip(hdr,[x for n,x in row]))for row in rs[1:]]))
                else:self.warnings.append('Table needs manual inspection. Column binding was not verified.')
        if t=='table':self.depth=max(0,self.depth-1)
def package(url,html):
    if not urlkey(url)or len(html)>150000:raise ValueError('Unsupported source')
    p=Page(url);p.feed(html);p.close()
    if p.depth:p.warnings.append('Unclosed table. Do not infer the field mapping.')
    return dict(source=url,content_sha256=sha256(html.encode()).hexdigest(),tables=p.tables[:4],
                context=[q for q in p.paragraphs if len(q)<=900][:6],links=p.links[:8],warnings=p.warnings,
                partial=bool(p.warnings or len(p.tables)>4 or len(p.links)>8 or len(p.paragraphs)>6 or any(len(q)>900 for q in p.paragraphs)))
class Progress:
    """Track changes in observed URLs and passages. No answer key, words from the task, or stop command."""
    def __init__(self):
        self.links=set();self.proofs=set();self.stale=0;self.sources=set()
    def observe(self,kind,r):
        if kind not in ('search_sources','read_source','web_fetch'):return None
        status=r.get('status','error');lead=False;newtext=False
        if kind=='search_sources':
            listed={urlkey(q.get('url'))for q in r.get('results',[])if isinstance(q,dict)}-{''}
            lead=bool(listed-self.links);self.links.update(listed)
        else:
            addr=urlkey(r.get('url'))
            text=[flat(s)for s in r.get('passages',[])if isinstance(s,str)and flat(s)]
            if status=='passages' and addr and text:
                self.links.add(addr);self.sources.add(addr)
                keys={sha256(s.encode()).hexdigest()for s in text};newtext=bool(keys-self.proofs);self.proofs.update(keys)
                for q in r.get('context_record',{}).get('links',[]):
                    u=urlkey(q.get('url'))
                    if u and u not in self.links:self.links.add(u);lead=True
        new=lead or newtext
        self.stale=0 if new else self.stale+1
        if self.stale<2:return None
        return dict(no_new_lead_or_passage=self.stale,distinct_pages_read=len(self.sources),
          next='Check the requested deliverable against the passages already read. Answer with the supporting source if sufficient. Follow a specific unresolved lead if it could change the answer. Otherwise say exactly what remains unverified. Repeating a result does not confirm it independently.')
def apply(r,kind,tracker):
    r=dict(r)
    signal=tracker.observe(kind,r)
    if signal:
        r['research_progress']={k:v for k,v in signal.items()if k!='next'}
        r['next']=signal['next']
    return r
