"""Use only the official DeepSeek endpoint with key held in process memory and synthetic inputs only."""
from base27 import *
import requests,getpass,threading
API='https://api.deepseek.com'
def key():
    x=os.environ.get('DEEPSEEK_API_KEY')or getpass.getpass('Private input ready: ')
    if not re.fullmatch(r'sk-[a-zA-Z0-9_-]{20,90}',x):raise ValueError('Key format not recognized')
    return x
def send(k,uri,body=None):
    assert uri in ('/user/balance','/models','/chat/completions')
    try:
        with requests.Session()as s:
            s.trust_env=False
            r=s.request('GET'if body is None else 'POST',API+uri,headers={'Authorization':'Bearer '+k},json=body,allow_redirects=False,timeout=(12,90))
            if r.status_code!=200:raise RuntimeError('Provider returned status '+str(r.status_code))
            return r.json()
    except requests.RequestException as ex:raise RuntimeError('API transport '+type(ex).__name__)from None
def balance(k):
    return {v['currency']:float(v['total_balance']) for v in send(k,'/user/balance')['balance_infos']}
def test():
    k=key()
    avail=balance(k)
    ids=[v['id']for v in send(k,'/models')['data']]
    print('Authenticated. Funding available:',any(v>0 for v in avail.values()),'currency',list(avail),'models',ids[:9],flush=True)
if __name__=='__main__':test()
