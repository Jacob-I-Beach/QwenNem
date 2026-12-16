"""Small discovery adapters. Returned links and snippets are leads, never page evidence."""
from urllib.parse import urljoin,urlsplit,urlencode,unquote
import collections,json,math,re,time,zlib,threading
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET
from transport31 import Failure,require,public,get,clean,hostname
from pages31 import flat,words,html,url_anchor
_DIRECTORIES={};_lock=threading.Lock()
def directory(name,builder):
    with _lock:
        prior=_DIRECTORIES.get(name)
        if prior and prior[0]>time.monotonic():return prior[1]
    entries=builder()
    with _lock:
        while len(_DIRECTORIES)>=5:_DIRECTORIES.pop(next(iter(_DIRECTORIES)))
        _DIRECTORIES[name]=(time.monotonic()+1200,entries)
    return entries
def xml(body):
    require(b'<!doctype'not in body.lower()and b'<!entity'not in body.lower(),'unsafe_feed')
    return ET.fromstring(body)
def bing(q,d):
    u='https://www.bing.com/search?'+urlencode(dict(q=q+(' site:'+d if d else ''),format='rss',mkt='en-US'))
    x=xml(get(u,seconds=9,accept='application/rss+xml, application/xml').body)
    return [(r.findtext('link',''),r.findtext('title',''),flat(re.sub(r'<[^>]+>',' ',r.findtext('description','')))[:350])for r in x.findall('.//item')[:16]]
def papers(q):
    u='https://api.crossref.org/works?'+urlencode({'query.bibliographic':q,'rows':10,'select':'title,URL,published'})
    v=json.loads(get(u,seconds=9).body)
    return [(r.get('URL',''),(r.get('title')or [''])[0],str((r.get('published')or{}).get('date-parts',[['']])[0][0]))for r in v['message']['items']]
def reference(q):
    u='https://en.wikipedia.org/w/api.php?'+urlencode(dict(action='query',list='search',srsearch=q,srlimit=8,format='json'))
    v=json.loads(get(u,seconds=9).body)
    return [('https://en.wikipedia.org/wiki/'+r['title'].replace(' ','_'),r['title'],flat(re.sub('<[^>]*>',' ',r['snippet']))[:345])for r in v['query']['search']]
def sitemap(u):
    u=public(u)
    def load():
        v=get(u,seconds=9);root=xml(v.body);kind=root.tag.rsplit('}',1)[-1]
        require(kind=='urlset','site_needs_leaf_sitemap')
        out=[]
        for el in root.findall('./{*}url/{*}loc'):
            if len(out)>=15000:break
            value=el.text or''
            try:
                k=public(value)
                if urlsplit(k).hostname!=urlsplit(v.final).hostname:continue
                label=unquote(urlsplit(k).path).strip('/').replace('/',' ').replace('-',' ').replace('_',' ')
                out.append((k,label[:200],''))
            except Failure:continue
        return out
    return directory(u,load)
def sphinx(base):
    u=public(base.rstrip('/')+'/objects.inv')
    def load():
        v=get(u,limit=1800000,seconds=9,allow_binary=True)
        require(v.body.startswith(b'# Sphinx inventory version 2'),'unknown_inventory')
        raw=v.body.split(b'\n',4)[4];obj=zlib.decompressobj();data=obj.decompress(raw,8000001)
        require(obj.eof and len(data)<=8000000,'large_inventory')
        entries=[]
        for line in data.decode('utf8').splitlines()[:75000]:
            m=re.match(r'(.+?)\s+(\S+:\S+)\s+-?\d+\s+(\S+)\s+(.+)',line)
            if not m:continue
            name,kind,path,label=m.groups()
            if path.endswith('$'):path=path[:-1]+name
            if kind.startswith('py:')or kind in ('std:doc','std:label'):
                entries.append((urljoin(v.final,path),name if label=='-'else label,kind))
        return entries
    return directory(u,load)
def apple():
    def load():
        u=get('https://support.apple.com/en-us/108044',seconds=9)
        doc=html.fromstring(u.decode())
        return [(url_anchor(el.get('href'),u.final),flat(el.text_content()),'')for el in doc.xpath('//a[@href]')if 'tech specs'in el.text_content().casefold()]
    return directory('apple-directory',load)
def citations(q,index):
    # A supplied entry point uses that public page only. Otherwise use the first
    # encyclopedia match as an index of references. Links are leads, not proof.
    if index:entry=public(index)
    else:
        hits=reference(q)
        if not hits:return []
        entry=public(hits[0][0])
    def load():
        doc=get(entry,seconds=9)
        require(doc.mime in ('text/html','application/xhtml+xml'),'need_html_index')
        dom=html.fromstring(doc.decode(),parser=html.HTMLParser(no_network=True,huge_tree=False))
        dest=urlsplit(doc.final).hostname
        rows=[]
        for a in dom.xpath('//a[@href]')[:11000]:
            raw=url_anchor(a.get('href',''),doc.final)
            if not raw:continue
            host=urlsplit(raw).hostname
            if host==dest or (not index and any(host.endswith('.'+suffix)for suffix in ('wikipedia.org','wikimedia.org','wikidata.org','wikimediafoundation.org'))):continue
            label=flat(a.text_content())or unquote(urlsplit(raw).path).strip('/')
            if not label:continue
            rows.append((raw,label[:165],host,doc.final))
            if len(rows)>=1200:break
        return rows
    return directory(('external',entry),load)
def terms(text):
    return {v[:-1]if len(v)>4 and v.endswith('s')else v for v in words(text)}
def routes(q,domain,collection,index):
    if collection=='citations':return [('external links',lambda:citations(q,index))]
    if collection=='papers':return [('Crossref',lambda:papers(q))]
    if collection=='reference':return [('Wikipedia',lambda:reference(q))]
    if collection=='site':
        require(bool(index)or bool(domain),'provide_sitemap_or_domain')
        return [('sitemap',lambda:sitemap(index or 'https://'+domain+'/sitemap.xml'))]
    if collection=='docs':
        require(index,'provide_sphinx_docs_root')
        return [('Sphinx',lambda:sphinx(index))]
    require(collection=='web','unknown_search_collection')
    jobs=[('Bing RSS',lambda:bing(q,domain))];qwords=set(words(q))
    if 'python'in qwords or domain=='docs.python.org':
        jobs.append(('Python inventory',lambda:sphinx('https://docs.python.org/3/')))
    if qwords&{'wai','wcag','w3c','accessibility'}or domain=='www.w3.org':
        jobs.append(('WAI map',lambda:sitemap('https://www.w3.org/WAI/sitemap.xml')))
    if 'iphone'in qwords:jobs.append(('Apple directory',apple))
    r=re.search(r'(?i)\brfc[\s-]?([1-9][0-9]{1,4})\b',q)
    if r:
        k=r[1];jobs.append(('RFC locator',lambda:[('https://www.rfc-editor.org/rfc/rfc'+k+'.html','RFC '+k,'Identifier lookup, verify the page')]))
    return jobs
def search(queries,domain='',collection='web',index='',limit=8):
    require(type(queries)==list and 1<=len(queries)<=3,'use_one_to_three_queries')
    qs=list(dict.fromkeys(clean(q)for q in queries))
    if domain:domain=hostname(domain)
    if index:
        require(collection in ('site','docs','citations'),'index_only_for_site_docs_citations')
        index=public(index);host=urlsplit(index).hostname
        if collection!='citations':
            if domain:require(host==domain or host.endswith('.'+domain),'domain_mismatch')
            else:domain=host
    require(isinstance(domain,str)and isinstance(collection,str)and isinstance(index,str),'invalid_search_options')
    require(type(limit)==int and 1<=limit<=12,'limit_1_to_12')
    if collection in ('site','docs')and not index and domain: index='https://'+domain+('/sitemap.xml'if collection=='site'else'/')
    jobs=[(i,n,fn)for i,q in enumerate(qs)for n,fn in routes(q,domain,collection,index)]
    warnings=[];providers=[];found={}
    def fetch(job):
        try:return job[2](),None
        except Failure as x:return [],x.reason
        except Exception:return [],'unusable_response'
    with ThreadPoolExecutor(max_workers=4)as pool:
        for (i,n,_),(batch,status)in zip(jobs,pool.map(fetch,jobs)):
            if status or not batch:
                warnings.append({'provider':n,'query_index':i,'issue':status or'empty_index'})
                continue
            providers.append(n)
            specific=terms(qs[i]) - {'python','w3c','wai','apple','rfc'}
            target=terms(qs[i]);specific=specific or target
            for j,row in enumerate(batch):
                url,title,snippet=row[:3]
                if not (url and title):continue
                if not isinstance(url,str)or not isinstance(title,str):continue
                lab=terms(title);coverage=lab&specific
                if not coverage and n in ('sitemap','Python inventory','WAI map','Sphinx'):continue
                try:link=public(url)
                except Failure:continue
                host=urlsplit(link).hostname
                if domain and not (host==domain or host.endswith('.'+domain)):continue
                fragment=urlsplit(url).fragment
                if fragment:link+='#'+fragment
                path=terms(unquote(urlsplit(link).path));desc=terms(snippet)
                hits=(lab|path|desc)&specific
                if not hits and n!='RFC locator' and not(n=='external links'and domain):continue
                score=(5*len(lab&specific)+3*len(path&specific)+len(desc&specific)+len(lab&target))/max(len(specific),1)
                if n in ('WAI map','Python inventory','Sphinx','sitemap','Apple directory'):
                    score+=2.5
                    if n=='Apple directory':
                        if any(x.isdigit()and x not in lab for x in target):continue
                        score-=2*len((lab^target)&{'pro','max','plus','air','mini'})
                if n=='RFC locator':score+=10
                if n in ('Python inventory','Sphinx'):
                    if lab==specific:score+=8
                    if 'py:'in snippet:score+=1
                if n in ('WAI map','sitemap'):
                    if re.search(r'\.[a-z]{2}(?:-[a-z]+)?$',url):score-=1.5
                    score-=min(len(lab-target)*.1,1)
                score-=min(j,50)*.005
                weak=len(hits)<max(1,math.ceil(len(specific)*.5)) and n!='RFC locator'
                if link not in found or score>found[link][0]:
                    found[link]=(score,dict(title=flat(title)[:145],url=link,index=n,match='weak'if weak else'candidate',query_index=i))
                    if len(row)==4:found[link][1]['discovered_on']=row[3]
    selections=[];others=[];by=collections.Counter()
    for score,item in sorted(found.values(),key=lambda v:(v[1]['match']=='weak',-v[0])):
        domain0=urlsplit(item['url']).hostname
        if not domain and by[domain0]>=2:others.append(item)
        else:selections.append(item);by[domain0]+=1
    result=(selections+others)[:limit]
    if not result or all(v['match']=='weak'for v in result):warnings.append(dict(issue='weak_or_absent_matches_try_different_terms_or_specific_index'))
    return dict(status='found'if result else'no_results',providers=sorted(set(providers)),results=result,warnings=warnings,
            evidence=False,next='Read an original page and verify the match. A title, discovery URL or failed lookup is not evidence.')
