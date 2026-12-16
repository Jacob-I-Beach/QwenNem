"""Read-only HTTPS GET for public reference documents. No cookies, auth, proxy or script engine."""
import re,ipaddress,ssl,http.client,socket,time,hashlib,threading
from urllib.parse import urlsplit,urlunsplit,parse_qsl,unquote,urljoin,quote
from dataclasses import dataclass
from datetime import datetime,timezone
AGENT="LocalResearchReader/1.0 (public research documents)"
TLS=ssl.create_default_context()
SENSITIVE=re.compile(r'(?i)(?:\b(?:password|bearer|authorization|secret|api[-_ ]?key|token)\s*[:=]|\b(?:sk-|ghp_|github_pat_)[a-z0-9_-]{10,}|[a-z]:[\\/]|\\\\|/users/|/home/|@[\w.-]+\.[a-z]{2,})')
PRIVATE=re.compile(r'(?:^|\.)(?:localhost|local|internal|ts\.net|localdomain|home|intranet|lan|onion|home\.arpa|invalid|test|example)$',re.I)
SECRETKEY=re.compile('(?i)(?:^|[-_])(?:access[-_]?token|api[-_]?key|token|key|auth|password|secret|signature|session|credential|sig|code_verifier|jwt)(?:$|[-_])')
class Failure(Exception):
    def __init__(self,reason):self.reason=reason;super().__init__(reason)
def require(ok,reason):
    if not ok:raise Failure(reason)
def stamp():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def clean(x,public=True,limit=260):
    require(type(x)==str and 1<=len(x.strip())<=limit,'invalid_text_length')
    if public:require(not SENSITIVE.search(x)and not any(ord(c)<32 for c in x),'remove_private_details')
    return ' '.join(x.split())
def hostname(v):
    try:h=v.rstrip('.').encode('idna').decode('ascii').lower()
    except (ValueError,AttributeError,UnicodeError):raise Failure('invalid_host')
    require('.' in h and len(h)<=253 and not PRIVATE.search(h)and all(re.fullmatch('[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',a)for a in h.split('.'))and not h.split('.')[-1].isdigit(),'nonpublic_host')
    return h
def public(url):
    require(isinstance(url,str)and 1<=len(url)<=2600 and not re.search(r'[\s\\\x00-\x1f\x7f]',url),'invalid_url')
    try:
        u=urlsplit(url)
        require(u.scheme=='https'and u.hostname and u.username is None and u.password is None and u.port in (None,443),'public_https_required')
        host=hostname(u.hostname)
        require(not any(SECRETKEY.search(k)for k,v in parse_qsl(u.query,keep_blank_values=True,max_num_fields=64)),'signed_or_authenticated_url')
        require(not SENSITIVE.search(unquote(u.query))and not re.search(r'[\r\n\x00\\]',unquote(u.path)),'invalid_url')
        return urlunsplit(('https',host,quote(u.path or '/',safe="/%:@!$&'()*+,;=-._~"),quote(u.query,safe="/%:@!$&'()*+,;=-._~?"),''))
    except (UnicodeError,ValueError,TypeError):raise Failure('invalid_url')
def valid(ip):
    v=ipaddress.ip_address(ip)
    if v.version==6:
        if v.ipv4_mapped:return valid(str(v.ipv4_mapped))
        if v.sixtofour is not None or v.teredo is not None or v in ipaddress.ip_network('64:ff9b::/96'):return False
    return v.is_global and not v.is_multicast and not v.is_reserved and not v.is_link_local
@dataclass(frozen=True)
class Response:
    final:str
    body:bytes
    mime:str
    charset:str='utf-8'
    retrieved:str=''
    @property
    def sha(self):return hashlib.sha256(self.body).hexdigest()
    def decode(self):
        try:return self.body.decode(self.charset or 'utf8',errors='replace')
        except LookupError:return self.body.decode('utf8',errors='replace')
def _get(url,limit=4_000_000,seconds=16,allow_binary=False,accept=None):
    deadline=time.monotonic()+seconds
    def left(t):
        remain=deadline-time.monotonic()
        require(remain>.01,'timeout')
        return min(t,remain)
    for _ in range(5):
        url=public(url);u=urlsplit(url)
        try:
            peers=list(dict.fromkeys(v[4][0] for v in socket.getaddrinfo(u.hostname,443,type=socket.SOCK_STREAM)))
            require(peers and all(valid(ip)for ip in peers),'nonpublic_address')
            conn=http.client.HTTPSConnection(u.hostname,timeout=left(6),context=TLS)
            try:
                for ip in sorted(peers,key=lambda s:':'in s)[:3]:
                    try:
                        sock=socket.create_connection((ip,443),timeout=left(3))
                        try:conn.sock=TLS.wrap_socket(sock,server_hostname=u.hostname)
                        except Exception:sock.close();raise
                        break
                    except ssl.SSLCertVerificationError:raise
                    except OSError:continue
                require(conn.sock is not None,'connection_failed')
                conn.sock.settimeout(left(7))
                conn.request('GET',u.path+('?'+u.query if u.query else''),headers={'User-Agent':AGENT,'Accept':accept or 'text/html, application/xhtml+xml, application/pdf, application/json, text/plain, application/xml, application/rss+xml','Accept-Encoding':'identity'})
                res=conn.getresponse()
                if res.status in (301,302,303,307,308)and res.getheader('Location'):
                    url=urljoin(url,res.getheader('Location'));continue
                require(res.status==200,'http_'+str(res.status))
                require((res.getheader('Content-Encoding')or'identity').lower()=='identity','unsupported_encoding')
                mime=res.headers.get_content_type().lower()
                require(allow_binary or mime.startswith('text/')or mime in ('application/xhtml+xml','application/json','application/pdf','application/xml','application/atom+xml','application/rss+xml') or mime.endswith(('+json','+xml')),'unsupported_content')
                require(res.length is None or res.length<=limit,'download_limit')
                buf=bytearray()
                while True:
                    if conn.sock:conn.sock.settimeout(left(6))
                    left(6)
                    part=res.read1(min(65536,limit+1-len(buf)))
                    if not part:break
                    buf.extend(part);require(len(buf)<=limit,'download_limit')
                require(not res.length,'incomplete_download')
                return Response(url,bytes(buf),mime,res.headers.get_content_charset()or'utf-8',stamp())
            finally:conn.close()
        except ssl.SSLError:raise Failure('tls_failed')
        except TimeoutError:raise Failure('timeout')
        except (ValueError,OSError,http.client.HTTPException):raise Failure('connection_failed')
    raise Failure('redirect_limit')

# Bound HTTP work across requests, including parallel MCP invocations.
_POOL=threading.BoundedSemaphore(4)
def get(url,*a,**kw):
    if not _POOL.acquire(timeout=8):raise Failure('reader_busy')
    try:return _get(url,*a,**kw)
    finally:_POOL.release()
