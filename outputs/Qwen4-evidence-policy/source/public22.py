"""Optional online CPU reproducer on two public Amazon help pages, never on user inputs.
Store hashes, link provenance and extracted numbers only. The primary experiment never calls this."""
from base22 import *
import grid22,requests,evidence22
from decimal import Decimal as D,ROUND_HALF_UP
START='https://kdp.amazon.com/en_US/help/topic/'
def inspect():
    def site(id):
        assert id in ('G201834340','G201834330')
        url=START+id
        with requests.Session()as s:
            s.trust_env=False
            r=s.get(url,timeout=15,allow_redirects=False,headers={'Accept-Language':'en-US', 'User-Agent':'Mozilla/5.0 (Local research validation)'})
            r.raise_for_status()
            assert r.status_code==200 and 'text/html'in r.headers.get('Content-Type','')
            return grid22.scan(url,r.content),r.content
    price,html=site('G201834340')
    link=next(u for title,u in price['links']if title.casefold()=='paperback royalty'and u==START+'G201834330')
    tier,ht=site(link.split('/')[-1])
    refs={};fees={};brackets=[]
    for name,page,body in [('cost',price,html),('royalty',tier,ht)]:
        for t in page['tables']:
            for q in t['values']:
                if q['row_id']!='Amazon.com':continue
                field=' '.join(q['field']).casefold()
                if name=='cost' and q['section'] and re.search(r'black ink with 24-110 pages',q['section'],re.I)and field.endswith('fixed cost'):
                    key='large'if field.startswith('large trim')else'regular'if field.startswith('regular trim')else None
                    if key:
                        assert key not in fees
                        fees[key]=dict(usd=q['value'].split(' ')[0],location=[q['table'],q['row'],q['column']])
                        if key=='large':
                            dims=list(map(D,re.findall(r'(\d+(?:\.\d+)?) inches',field)))
                            assert len(dims)==2
                if name=='royalty'and 'royalty' in field:
                    side='low'if 'below'in field else 'high'if 'above'in field else None
                    if side:brackets.append(dict(bound=side,price=q['value'].split()[0],percent=int(re.search(r'(\d+)%',field)[1]),location=[q['table'],q['row'],q['column']]))
        refs[name]=dict(url=START+('G201834340'if name=='cost'else'G201834330'),sha256=page['sha256'],html_bytes=len(body),parsed_tables=len(page['tables']),skips=page['unresolved'])
    assert set(fees)=={'regular','large'}and len(brackets)==2
    lo,hi=sorted(brackets,key=lambda t:D(t['price']))
    assert D(hi['price'])-D(lo['price'])==D('0.01')and lo['bound']=='low'and hi['bound']=='high'
    def n(v):return str(v.quantize(D('.01'),rounding=ROUND_HALF_UP))
    def rate(p):return D((lo if p<=D(lo['price'])else hi)['percent'])/100
    def cost(x,y):return D(fees['large' if D(x)>dims[0]or D(y)>dims[1]else'regular']['usd'])
    cases=[]
    for x,y in [('6','9'),('8.5','11')]:
        for ask in ['7.99','8.99',lo['price'],hi['price']]:
            gross=D(ask)*rate(D(ask));fee=cost(x,y)
            cases.append(dict(trim=x+' x '+y,price=ask,cost=n(fee),share=str(rate(D(ask))),royalty=n(gross-fee)))
    baseline=evidence22.package(refs['cost']['url'],grid22.html.tostring(grid22.html.fromstring(html).xpath('//table')[0],encoding='unicode'))
    assert not baseline['tables']and baseline['warnings']
    tests=grid22.test()
    return dict(retrieved=now(),sources=refs,links_in_source=link,also_links_general_royalties=any('G202181110'in u for _,u in price['links']),checked='CPU, supervised selection of row type and English headings. No LLM or hidden answer provided to the grid parser. The extracted numbers are not an estimate of profit or real sales. Separate from the frozen synthetic reader trial.',
        assumptions='Amazon.com. 80-page paperback with black interior on white paper, ordinary direct distribution. USD. Decimal examples use nearest cent, half up.',
        width_height_in=[str(x)for x in dims],fees=fees,rates=brackets,derived=cases,grid_sentinels=tests,simple_reader_declined=True)
if __name__=='__main__':
    proof=inspect()
    print(proof['fees'],proof['rates'],proof['derived'][-4:])
    save(OUT/'public-control.json',proof)
