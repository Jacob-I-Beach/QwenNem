"""Bounded public reference index and evidence-aware fallback. No active network probes."""
from pathlib import Path
import sqlite3,json,hashlib,time,http.client,urllib.parse,re,contextlib,os,copy
TITLES={'science.nasa.gov','docs.python.org','www.nasa.gov','www.rfc-editor.org','www.w3.org'}
STOP=set('a an at be by the to from about have where can for and of or is was it in current find latest page search source sources official with read use this what how do does many version reference give my as public please me on up using'.split())
def keywords(t):
    return list(dict.fromkeys(w for w in re.findall(r'[a-z0-9]+',t.lower())if len(w)>1 and w not in STOP))[:24]
def eligible(url):
    try:p=urllib.parse.urlsplit(url)
    except (TypeError,ValueError):return False
    return bool(p.scheme=='https'and p.netloc in TITLES and not p.query and re.fullmatch(r'/[A-Za-z0-9_/.-]{1,256}',p.path) and re.fullmatch(r'[A-Za-z0-9_.-]{0,100}',p.fragment))
class Library:
    def __init__(self,path):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.db()as db:
            db.execute('CREATE VIRTUAL TABLE IF NOT EXISTS leaf USING fts5(url UNINDEXED,host UNINDEXED,title,body,stamp UNINDEXED,signature UNINDEXED)')
    @contextlib.contextmanager
    def db(self):
        with contextlib.closing(sqlite3.connect(self.path,timeout=3))as d,d:
            d.row_factory=sqlite3.Row
            yield d
    def add(self,url,title,body,stamp):
        if not eligible(url)or not title or not body or not stamp:return False
        body=' '.join(body.split())[:650];title=' '.join(title.split())[:150]
        sig=hashlib.sha256((url+'\n'+body).encode()).hexdigest()
        with self.db()as db:
            if db.execute('SELECT rowid FROM leaf WHERE signature=?',(sig,)).fetchone():
                db.execute('UPDATE leaf SET stamp=? WHERE signature=?',(stamp,sig))
            else:
                db.execute('INSERT INTO leaf VALUES(?,?,?,?,?,?)',(url,urllib.parse.urlsplit(url).hostname,title,body,stamp,sig))
                db.execute('DELETE FROM leaf WHERE rowid NOT IN (SELECT rowid FROM leaf ORDER BY stamp DESC,rowid DESC LIMIT 3000)')
        return True
    def index(self,query,host='',url=None):
        words=keywords(query)
        if not words:return []
        match=' OR '.join('"'+w+'"'for w in words)
        with self.db()as db:
            sql='SELECT *,bm25(leaf,0,0,1,2) AS score FROM leaf WHERE leaf MATCH ?'
            args=[match]
            if url is not None:
                sql+=' AND url=?';args.append(url)
            if host:
                sql+=' AND (host=? OR substr(host, -length(?)-1)=?)';args.extend([host,host,'.'+host])
            rows=db.execute(sql+' ORDER BY score,stamp DESC LIMIT 60',args).fetchall()
        picked=[];seen=set()
        for row in rows:
            link=row['url']
            if not eligible(link) or link in seen:continue
            if hashlib.sha256((link+'\n'+row['body']).encode()).hexdigest()!=row['signature']:continue
            if not set(keywords(row['title']+' '+row['body']))&set(words):continue
            seen.add(link)
            picked.append(dict(title=row['title'],url=link,excerpt=row['body'],retrieved_utc=row['stamp'],origin='local_snapshot',live_verified=False))
            if len(picked)==4:break
        return picked
def annotate(tools):
    entries=copy.deepcopy(tools)
    for t in entries:
        if t['name']in ('search_sources','read_source'):
            t['description']+=' Live public lookup by default. On a connection failure use dated local results if relevant. A cached copy cannot verify a current fact. Set offline_only for local search without a network request.'
            t['inputSchema']['properties']['offline_only']={'type':'boolean','description':'Skip all online lookups for this call.'}
    return entries
class Router:
    def __init__(self,lib,provider,offline=False):
        self.lib=lib;self.p=provider;self.offline=offline;self.cooldown={}
    def local(self,name,a,why):
        isread=name=='read_source'
        q=a.get('focus','') if isread else a.get('query','')
        if a.get('collection')=='papers':hits=[]
        else:hits=self.lib.index(q,str(a.get('domain','')).lower().strip()if not isread else '',a.get('url')if isread else None)
        out=dict(status='snapshot' if hits else 'no_snapshot',availability=why,origin='local_index',live_verified=False,results=hits,
            next='Only dated saved excerpts are available. State the source, date and limits. Do not claim present-day verification. Stop if the requested fact is missing or the user requires live confirmation.')
        if isread:out.update(url=a.get('url'),passages=[r['excerpt']for r in hits])
        return out
    def lookup(self,name,a):
        assert name in ('search_sources','read_source')
        a=dict(a);local=a.pop('offline_only',False)
        if type(local)!=bool:raise ValueError('offline_only must be a boolean')
        key='search:'+str(a.get('collection','web')) if name=='search_sources' else 'read:'+str(urllib.parse.urlsplit(a['url']).hostname)
        if self.offline or local:return self.local(name,a,'offline_only')
        if self.cooldown.get(key,0)>time.monotonic():return self.local(name,a,'recent_route_failure')
        try:
            if name=='search_sources':
                data=self.p.search(a['query'],a.get('domain',''),a.get('collection','web'))
                if not data.get('results')and data.get('warnings'):
                    # A provider warning is not proof of a device-wide outage.
                    return self.local(name,a,'search_provider_unavailable')
                if not data.get('results'):
                    return dict(data,status='no_results',origin='online_search',live_verified=False,availability='online_no_match',
                            next='The index answered with no matching link. Try a materially different query or a known primary URL if justified. An empty result does not establish absence.')
                return dict(data,origin='online_search',live_verified=False,availability='search_results_only')
            data=self.p.read(a['url'],a['focus'])
            if data.get('status')!='passages':
                return dict(data,origin='online_source',availability=data.get('status'),live_verified=False)
            stamped=data.get('retrieved_utc')
            result=dict(data,origin='online_source',live_verified=True,availability='read_ok')
            # Only already retrieved, bounded passages from explicitly allowed reference sites, never the user's query.
            if eligible(a['url']) and eligible(data['url'])and stamped:
                try:
                    for text in data['passages'][:5]:self.lib.add(data['url'],data.get('title','') or urllib.parse.urlsplit(data['url']).hostname,text,stamped)
                except (OSError,sqlite3.Error):result['storage_warning']='Reference index unavailable'
            return result
        except (OSError,http.client.HTTPException):
            self.cooldown[key]=time.monotonic()+30
            return self.local(name,a,'transport_failure')
        except ValueError as exc:
            if re.fullmatch(r'Public source returned HTTP \d+\.',str(exc)):
                return self.local(name,a,'source_http_error')
            raise
