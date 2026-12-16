"""CPU-only public reader test. No local model calls, chat data, GUI or real profile changes."""
import sys,time,os,hashlib,json,collections,subprocess,statistics,threading,re
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit,urljoin
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
H=Path(__file__).resolve().parent;O=H.parent.parent/'outputs';OUT=O/'Qwen4-web-research';T=O/'Qwen4-local/tools'
sys.path[:0]=[str(H),str(T)]
from transport31 import get,stamp,Failure
from pages31 import Document
import public_sources as old
import discover31,unit31
SAMPLES=[
('Python iterators','https://docs.python.org/3/library/itertools.html','batched strict','strict'),
('W3C tables','https://www.w3.org/WAI/tutorials/tables/irregular/','Teddy Bears Venus Sold','Teddy Bears'),
('JSON specification','https://www.rfc-editor.org/rfc/rfc8259.txt','interoperability','application/json'),
('Package metadata','https://pypi.org/pypi/packaging/json','requires_python','/info/version'),
('Attention paper','https://arxiv.org/pdf/1706.03762','multi-head attention','attention'),
('Web documentation','https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Retry-After','delay seconds','Retry-After')]
CASES=[
('python itertools batched strict','docs.python.org/3/library/itertools.html'),
('irregular table headers W3C','www.w3.org/WAI/tutorials/tables/irregular'),
('RFC 8259 JSON','www.rfc-editor.org/rfc/rfc8259'),
('python pathlib Path.walk','docs.python.org/3/library/pathlib.html'),
('W3C tables with two headers','www.w3.org/WAI/tutorials/tables/two-headers'),
('RFC 9110 HTTP semantics','www.rfc-editor.org/rfc/rfc9110'),
('MDN Retry-After HTTP header','developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Retry-After'),
('population of tokyo japan city','metro.tokyo.lg.jp'),
('Python collections Counter.total','docs.python.org/3/library/collections.html'),
('W3C WAI forms grouping','www.w3.org/WAI/tutorials/forms/grouping'),
('RFC 4180 CSV','www.rfc-editor.org/rfc/rfc4180'),
('NASA Mariner 10 mission','science.nasa.gov/mission/mariner-10')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,data):
    OUT.mkdir(exist_ok=True)
    (OUT/n).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
def search_screen():
    results=[]
    for q,want in CASES:
        # Capture the exact same live Bing response once for each pair of discovery paths.
        feeds={}
        def memo(url,*args,**kw):
            if url.startswith('https://www.bing.com/search?'):
                if url not in feeds:feeds[url]=get(url,accept='application/rss+xml, application/xml')
                return feeds[url]
            return get(url,*args,**kw)
        def base(url,accept,**kw):
            t=memo(url,accept=accept);return t.final,t.decode(),t.mime
        with patch.object(old,'download',base),patch.object(discover31,'get',memo):
            a=old.search(q);b=discover31.search([q])
        def score(x):
            hits=x['results'];urls=[h['url'].lower().split('#')[0].rstrip('/')for h in hits]
            def match(u):
                dest=urlsplit(u)
                return dest.hostname and (dest.hostname==want or dest.hostname.endswith('.'+want) or
                    dest.hostname+dest.path in [want.lower(),want.lower()+'.html',want.lower()+'.txt'])
            rank=next((i for i,url in enumerate(urls,1)if match(url)),None)
            return dict(count=len(hits),first_match=rank,top_six=rank is not None and rank<=6,providers=sorted(set(h['index']for h in hits)))
        results.append(dict(query=q,wanted=want,old=score(a),candidate=score(b),feed_hash=next(iter(feeds.values())).sha if feeds else None))
        assert len(feeds)==1
        print('Discovery',q,results[-1]['old']['first_match'],results[-1]['candidate']['first_match'],flush=True)
    save('discovery.json',dict(when=stamp(),pairs=results,rule='Same Bing feed in both conditions. Expected document among first six. The first eight queries are development examples. The final four are similar additional examples. No independent generalization estimate. A matching URL is only a lead.'))
class Client:
    def __init__(self,bridge=False):
        env={k:v for k,v in os.environ.items()if k.upper()in ('SYSTEMROOT','WINDIR','TMP','TEMP','PATH')}
        self.p=subprocess.Popen([sys.executable,'-I','-B','-u',str(H/'server31.py')]+(['--workbench']if bridge else[]),
            cwd=H,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        self.n=0
    def rpc(self,method,**p):
        self.n+=1;raw=(json.dumps(dict(jsonrpc='2.0',method=method,id=self.n,params=p))+'\n').encode()
        self.p.stdin.write(raw);self.p.stdin.flush()
        tok=self.p.stdout.readline();assert tok,'server stopped'
        reply=json.loads(tok);assert reply['id']==self.n and 'result'in reply
        return reply['result']
    def call(self,name,**p):
        resp=self.rpc('tools/call',name=name,arguments=p)
        return json.loads(resp['content'][0]['text'])
    def __enter__(self):
        self.rpc('initialize',protocolVersion='2025-06-18')
        return self
    def __exit__(self,*args):
        self.p.stdin.close()
        try:self.p.wait(12)
        except subprocess.TimeoutExpired:self.p.terminate();self.p.wait(6)
def open_screen():
    with Client(True)as pair:
        names=[t['name']for t in pair.rpc('tools/list')['tools']]
        assert names==['search_sources','read_source','inspect_source','workspace_inventory','verify_text_file','compute_check']
    with Client()as c:
        specs=c.rpc('tools/list')['tools']
        assert len(specs)==3 and all(q['annotations'].get('readOnlyHint')for q in specs)
        start=time.perf_counter()
        first=c.call('read_source',urls=[v[1]for v in SAMPLES])
        elapsed=time.perf_counter()-start
        data=[]
        for (label,url,focus,term),doc in zip(SAMPLES,first['documents'],strict=True):
            if doc['status']!='opened':
                data.append(dict(label=label,url=url,error=doc.get('error')));print(label,'error',doc);continue
            info={k:doc[k]for k in ['format','blocks','characters','sha256','links','sections','tables','retrieved_utc','warnings']}
            data.append(dict(info,label=label,url=url,opening=len(doc['blocks_returned'])))
            def inspect(**kw):return c.call('inspect_source',source_id=doc['source_id'],**kw)
            match=inspect(action='find',query=term)
            data[-1]['literal_hits']=match['matched_start_blocks']
            offset=1;ids=[];rounds=0;valid=True
            while offset:
                page=inspect(start=offset,limit=35)
                assert page['first_returned']==offset
                ids.extend(v['n']for v in page['blocks_returned'])
                offset=page['next'];rounds+=1
                assert rounds<=doc['blocks']
            assert ids==list(range(1,doc['blocks']+1))and page['stats']['all_extracted_blocks_returned']
            data[-1].update(reached_all=True,local_windows=rounds)
            cached=c.call('read_source',url=url,focus=focus)['documents'][0]
            assert cached['from_cache']and cached['source_id']==doc['source_id']
            data[-1]['reopen_without_network']=True
            if label=='W3C tables':
                tab=inspect(action='table',table=1)
                data[-1]['verified_table_cell']=any('Teddy Bears'in z['text']and 'Venus / Sold: 80,000'in z['text']for z in tab['blocks_returned'])
                outlined=inspect(action='outline')
                assert len(outlined['table_directory'])==2 and data[-1]['verified_table_cell']
                links=inspect(action='links',query='Two Headers')['entries']
                if links:
                    assert links[0]['url']=='https://www.w3.org/WAI/tutorials/tables/two-headers/'
                    ref=c.call('read_source',url=links[0]['ref'])['documents'][0]
                    data[-1]['followed_link']=ref['status']=='opened'and ref['url']==links[0]['url']
            print('Opened',label,doc['blocks'],rounds,match['matched_start_blocks'],flush=True)
        extra=c.call('search_sources',queries=['Python itertools batched strict','Python collections Counter.total','Python pathlib Path.walk'],domain='docs.python.org',open_count=4)
        probes=extra.get('opened_sources',{}).get('documents',[])
        details=dict(when=stamp(),standalone=[q['name']for q in specs],workbench=names,requests=first['requested'],opened=first['opened'],
            open_seconds=elapsed,documents=data,multi_query=dict(candidates=len(extra['results']),opened=sum(x['status']=='opened'for x in probes),matched_reference=False))
        if extra['results']:
            entry=extra['results'][0]
            rec=c.call('read_source',url=entry['ref'])['documents'][0]
            details['multi_query']['matched_reference']=bool(rec.get('url')==entry['url'].split('#')[0] and rec.get('from_cache'))
        save('pages.json',details)
        print('Batch',details['opened'],round(elapsed,3),details['multi_query'],flush=True)
def baseline():
    receipts=[]
    for label,url,focus,target in SAMPLES:
        try:
            x=old.read(url,focus)
            clips=x.get('passages',[])
            receipts.append(dict(label=label,url=url,focus=focus,status=x['status'],returned_characters=sum(map(len,clips)),passages=len(clips)))
        except Exception as exc:
            receipts.append(dict(label=label,url=url,focus=focus,status='unsupported_content'if 'not a supported'in str(exc)else'unavailable',returned_characters=0,passages=0))
    save('old-reader.json',receipts)
def plan():
    save('plan.json',dict(when=stamp(),checks=[dict(label=q,url=url,focus=x,term=y)for q,url,x,y in SAMPLES],queries=CASES,
        reference={p.name:sha(p)for p in [T/'workbench.py',T/'public_sources.py',T/'local_notes.py',T/'web-evidence.mjs']},
        scope='No assistant, application, GPU inference, user data or profile writes. Independent public HTTP retrieval only. Public test pages selected for format diversity.'))
if __name__=='__main__':
    if '--plan'in sys.argv:plan()
    if '--live'in sys.argv:
        save('regression.json',unit31.checks());search_screen();open_screen();baseline();print('Finished',stamp())
