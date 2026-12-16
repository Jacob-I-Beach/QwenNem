"""Build ordered, bounded document records. No language models or external entity expansion."""
import os,sys,json,time,subprocess,math,re,unicodedata,collections
from pathlib import Path
from urllib.parse import urljoin,urlsplit,unquote
from transport31 import Failure,public,require
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'packages'))
from lxml import html
BLOCK=860
STOP=set('a all an and are at be by do does for from get give have how in is it of on or that the this to use was what when where which who why with would you your source official current latest website'.split())
def words(t):
    return [v for v in re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',t).casefold()) if v not in STOP]
def flat(s):return ' '.join(s.split())
def url_anchor(value,base):
    try:
        raw=urljoin(base,value)
        a=public(raw);frag=urlsplit(raw).fragment
        return a+('#'+frag if frag else '')
    except (Failure,ValueError):return ''
def attrs(e):
    return {v for v in [e.get('id'),e.get('name') if e.tag=='a'else None]if v}
def pdf_text(raw):
    env={k:v for k,v in os.environ.items()if k.upper()in ('SYSTEMROOT','WINDIR','TMP','TEMP','PATH')}
    try:
        p=subprocess.run([sys.executable,'-I','-B',str(HERE/'pdf31.py')],input=raw,capture_output=True,timeout=10,env=env,
            cwd=HERE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        info=json.loads(p.stdout)
    except subprocess.TimeoutExpired:raise Failure('pdf_timeout')
    except (OSError,ValueError):raise Failure('pdf_unreadable')
    if 'error'in info:raise Failure(info['error'])
    return info['pages']
class Document:
    def __init__(self,res):
        self.url=res.final;self.mime=res.mime;self.sha=res.sha;self.time=res.retrieved
        self.title='';self.blocks=[];self.outline=[];self.anchors={};self.links=[];self.seen=set()
        self.tables=[];self.warnings=[];self.count=0;self.sections=[];self.pageno=None;self.linkset={}
        self.type='text'
        if self.mime=='application/pdf':
            self.type='pdf';self.warnings.append('pdf_text_only_layout_and_figures_unchecked')
            nums=[]
            for n,val in enumerate(pdf_text(res.body),1):
                self.pageno=n
                if not val.strip():nums.append(n);continue
                self.heading(1,'Page '+str(n));self.put(val,'text',True)
            if nums:self.warnings.append('empty_pdf_pages:'+','.join(map(str,nums)))
        elif self.mime in ('application/json',)or self.mime.endswith('+json'):
            self.type='json';self.structured(res.decode())
        elif self.mime in ('text/html','application/xhtml+xml'):
            self.type='html';self.html(res.decode())
        else:self.put(res.decode(),'text',True)
        require(self.blocks,'no_extractable_text')
        self.tokens=[set(words(b['text'])) for b in self.blocks]
        self.freq=collections.Counter(k for t in self.tokens for k in t)
        self.section_terms=[set(words(b.get('section','')))for b in self.blocks]
        self.weight=sum(len(str(a))for a in self.blocks+self.outline+self.links)+sum(map(len,self.tokens))*48
        self.weight+=len(self.anchors)*90
    def put(self,s,kind='text',preserve=False,**more):
        if not s:return
        t=s.strip()if preserve else flat(s)
        if not t:return
        self.count+=len(t)
        require(self.count<=2_200_000 and len(self.blocks)<33000,'extraction_limit')
        path=' / '.join(v for _,v in self.sections)[-180:]
        pos=0
        while pos<len(t):
            end=min(pos+BLOCK,len(t))
            if end<len(t):
                j=max(t.rfind('\n',pos,end),t.rfind(' ',pos,end))
                if j>pos+BLOCK//2:end=j+1
            b={'n':len(self.blocks)+1,'kind':kind,'text':t[pos:end],**more}
            if path:b['section']=path
            if self.pageno:b['page']=self.pageno
            if pos:b['continuation']=True
            self.blocks.append(b);pos=end
    def heading(self,level,t):
        if not t.strip():return
        while self.sections and self.sections[-1][0]>=level:self.sections.pop()
        self.sections.append((level,flat(t)[:105]))
        self.outline.append(dict(n=len(self.blocks)+1,level=level,title=flat(t)[:165]))
        self.put(t,'heading')
    def structured(self,text):
        def pairs(ps):
            obj={}
            for k,x in ps:
                if k in obj:raise ValueError
                obj[k]=x
            return obj
        def visit(node,key='',depth=0):
            require(depth<=48 and len(key)<=900,'json_depth_limit')
            if isinstance(node,(dict,list))and node:
                children=node.items()if isinstance(node,dict)else enumerate(node)
                for k,v in children:
                    part=str(k).replace('~','~0').replace('/','~1')
                    visit(v,key+'/'+part,depth+1)
            else:self.put(key+' = '+json.dumps(node,ensure_ascii=True,allow_nan=False),'json',True)
        try:visit(json.loads(text,object_pairs_hook=pairs))
        except (ValueError,OverflowError,RecursionError):
            self.blocks.clear();self.count=0;self.warnings.append('json_unresolved_raw');self.put(text,'text',True)
    def link(self,a,number):
        u=url_anchor(a.get('href',''),self.url)if a.get('href')else''
        if not u or u in self.linkset:return
        if len(self.links)>=5000:
            if 'link_list_limit'not in self.warnings:self.warnings.append('link_list_limit')
            return
        self.linkset[u]=len(self.links)+1
        self.links.append(dict(id=len(self.links)+1,near=number,label=flat(a.text_content())[:120],url=u))
    def table(self,element):
        number=len(self.tables)+1;first=len(self.blocks)+1
        for x in element.iter('a'):self.link(x,first)
        nested=element.xpath('.//table')
        cap=flat(' '.join(element.xpath('./caption//text()')))
        out=[];notes=[]
        try:
            if nested:raise ValueError
            grid={};total=0
            rows=element.xpath('./tr|./thead/tr|./tbody/tr|./tfoot/tr')
            if not rows or len(rows)>2100:raise ValueError
            for i,row in enumerate(rows):
                col=0
                for el in row.xpath('./td|./th'):
                    while (i,col)in grid:col+=1
                    a=int(el.get('rowspan','1'));b=int(el.get('colspan','1'))
                    if not(1<=a<=len(rows)-i and 1<=b<=128-col):raise ValueError
                    total+=a*b
                    if total>24000:raise ValueError
                    val=flat(' '.join(el.itertext()))
                    if len(val)*a*b>150000:raise ValueError
                    for r in range(i,i+a):
                        for c in range(col,col+b):
                            if (r,c)in grid:raise ValueError
                            grid[(r,c)]=(val,el.tag,el.get('scope',''))
                    col+=b
            ncol=max(j for i,j in grid)+1
            matrix=[[grid.get((i,c))for c in range(ncol)] for i in range(len(rows))]
            if any(None in row for row in matrix):raise ValueError
            hdr=0
            for row in matrix:
                if any(v[1]=='th' for v in row)and all((v[1]=='th' and v[2] not in ('row','rowgroup')) or (v[1]=='td' and not v[0])for v in row):hdr+=1
                else:break
            if not hdr or hdr==len(rows):
                notes.append('explicit_column_headers_unresolved');hdr=0
            labels=[' / '.join(dict.fromkeys(row[j][0]for row in matrix[:hdr]if row[j][0]))or f'c{j+1}'for j in range(ncol)]
            if len(set(labels))!=len(labels):labels=[f'{v} [column {i+1}]' if labels.count(v)>1 else v for i,v in enumerate(labels)]
            if sum(len(label)for label in labels)*len(rows)>900000:raise ValueError
            for i,row in enumerate(matrix):
                if i<hdr:content=' | '.join(el[0]for el in row)
                else:content=' | '.join(f'{labels[j]}: {v[0]}'for j,v in enumerate(row))
                out.append((i+1,content))
        except (TypeError,ValueError,OverflowError):
            notes=['layout_unresolved_use_original']
            out=[(0,' '.join(element.itertext()))]
        if cap:self.put(cap,'caption',table=number)
        for k,x in out:self.put(x,'table',table=number,row=k)
        self.tables.append(dict(id=number,first=first,last=len(self.blocks),caption=cap[:130],rows=len(out),warnings=notes))
        if notes:self.warnings.append('check_table_'+str(number))
    def html(self,text):
        try:
            tree=html.document_fromstring(text,parser=html.HTMLParser(no_network=True,remove_comments=True,recover=True,huge_tree=False))
        except (ValueError,TypeError,html.etree.LxmlError):raise Failure('unreadable_html')
        self.title=flat(tree.xpath('string(//title)'))[:190]
        if re.search(r'(?i)just a moment|verify you are human|access denied|checking your browser|attention required|are you a robot|sign in to continue',self.title):raise Failure('access_barrier')
        for e in tree.xpath('//script|//style|//noscript|//template|//svg|//iframe|//canvas|//*[@hidden]|//*[@aria-hidden="true"]'):
            if e.getparent()is not None:e.drop_tree()
        breaks=set('address article aside blockquote dd div dl dt figcaption footer form header hr li main nav ol p section summary ul br'.split())
        acc=[]
        def flush():
            if acc:self.put(''.join(acc));acc.clear()
        def walk(el,depth=0):
            if not isinstance(el.tag,str):return
            require(depth<240,'html_depth_limit')
            tag=el.tag
            if tag in breaks or tag in ('table','pre','title')or re.fullmatch('h[1-6]',tag):flush()
            for x in attrs(el):self.anchors.setdefault(x,len(self.blocks)+1)
            if tag=='table':self.table(el);return
            if tag=='a':self.link(el,len(self.blocks)+1)
            if tag=='pre':self.put(el.text_content(),'code',True);return
            if re.fullmatch('h[1-6]',tag):
                for sub in el.iter('a'):self.link(sub,len(self.blocks)+1)
                self.heading(int(tag[1]),el.text_content());return
            if el.text:acc.append(el.text)
            for child in el:
                walk(child,depth+1)
                if child.tail:acc.append(child.tail)
            if tag in breaks:flush()
        body=tree.find('body')
        if body is None:raise Failure('no_html_body')
        walk(body);flush()
        if self.count<400 and re.search(r'(?i)enable javascript|requires javascript|browser check|verify (?:that )?you are human',flat(' '.join(z['text']for z in self.blocks))):
            raise Failure('needs_rendering_or_access')
        if self.count<120:self.warnings.append('sparse_static_text')
    def info(self):
        return dict(url=self.url,title=self.title,format=self.type,sha256=self.sha,retrieved_utc=self.time,blocks=len(self.blocks),
          sections=len(self.outline),characters=self.count,tables=len(self.tables),links=len(self.links),
          warnings=self.warnings[:18],coverage='extracted_text_only')
    def rank(self,q,anchor='',floor=1):
        query=set(words(q));literal=q.strip().casefold()
        ranked=[]
        for i,(t,b)in enumerate(zip(self.tokens,self.blocks)):
            if i+1<floor:continue
            match=t&query;at_anchor=self.anchors.get(anchor)==i+1 and bool(anchor)
            exact=literal and literal in b['text'].casefold()
            if not (match or exact or at_anchor):continue
            score=8*int(at_anchor)+6*int(bool(exact))+sum(1+math.log((len(self.blocks)+1)/(self.freq[w]+1))for w in match)
            score+=.45*len(query&self.section_terms[i])
            ranked.append((-score,i+1))
        return [n for sc,n in sorted(ranked)]
