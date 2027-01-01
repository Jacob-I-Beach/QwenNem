"""Verify the public twelve-publisher summary offline. Python 3.10+, standard library only.

This checks the frozen public rows and recomputes the arithmetic. It cannot verify
passage content independently without the withheld text and scoring expressions.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

OBSERVATIONS_SHA256 = 'a207a389fd5851dcebc895c4d807967de411c8fab375911f64d9dcb3cfc2f0c8'
VISIBILITY_SHA256 = '4474acf8f0a24f3520daafedbe38db1d99cc085773cf1f4fd853f51e19dba265'
STATES = {'passages','deep_article','blocked','access_barrier','empty','too_large',
          'unavailable','already_read','no_matching_passage','paused','no_lead'}
DENIED = {202,401,402,403,406,407,429,451,503}
FIELDS = ['calls','fresh','reuse','paused','errors','cpu','cpu_success']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def shape(obj, expected):
    require(isinstance(obj,dict) and set(obj) == set(expected.split()), 'Unexpected field set')


def encoded(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)


def integer(value, maximum, minimum=0):
    require(type(value) is int and minimum <= value <= maximum,'Invalid count or rank')


def validate_page(p):
    shape(p,'status http blocks match live indexed')
    require(p['status'] in STATES, 'Unexpected read status')
    if p['http'] is not None:
        integer(p['http'],599,100)
    integer(p['blocks'],32000)
    require((p['blocks'] > 0) == (p['status'] in {'passages','deep_article'}),'Invalid block count')
    if p['match'] is not None:
        integer(p['match'],p['blocks'],1)
    require(type(p['live']) is bool and type(p['indexed']) is bool,'Invalid support flag')
    require(int(p['live'])+int(p['indexed']) == int(p['match'] is not None),'Support requires one match')


def validate_row(r):
    shape(r,'id group query host reference search home links nav control cost held')
    url = urlsplit(r['reference'])
    require(url.scheme == 'https' and url.netloc == r['host'] and not url.query and not url.fragment
            and re.fullmatch(r'[a-z0-9.-]+',r['host']) and re.fullmatch(r'/[-a-zA-Z0-9_/]+',url.path)
            and url.path != '/', 'Unexpected publisher or reference URL')
    require(isinstance(r['query'],str) and 1 < len(r['query']) <= 240 and r['query'].endswith('?'),
            'Invalid synthetic question')
    s = r['search']
    shape(s,'status hits safe rank exact_rank host_rank page')
    require(s['safe'] is True and s['status'] in
            {'no_results','weak_matches','found','providers_unavailable','alternate_leads'},'Search result flags')
    integer(s['hits'],20)
    for k in ('rank','host_rank','exact_rank'):
        if s[k] is not None:
            integer(s[k],min(3,s['hits']),1)
    if s['rank'] is not None:
        require(s['host_rank'] and s['host_rank'] <= s['rank'],'Inconsistent selected rank')
    if s['exact_rank'] is not None:
        require(s['rank'] and s['rank'] <= s['exact_rank'],'Inconsistent control rank')
    require((s['rank'] is None) == (s['page']['status']=='no_lead'),'Lead/read inconsistency')
    integer(r['links'],2000)
    require(isinstance(r['nav'],list) and len(r['nav']) <= min(2,r['links']),'Link budget')
    ranks = []
    for link in r['nav']:
        shape(link,'rank overlap exact page')
        integer(link['rank'],r['links'],1)
        integer(link['overlap'],len(r['query'].split()),1)
        require(type(link['exact']) is bool, 'Invalid exact URL flag')
        ranks.append((-link['overlap'],link['rank']))
    require(ranks == sorted(ranks) and len({v[1] for v in ranks}) == len(ranks),'Link selection order')
    require(not r['links'] or r['home']['blocks'] > 0,'Missing homepage')
    held = False
    pages = [s['page'],r['home'],*[n['page'] for n in r['nav']],r['control']]
    for i,p in enumerate(pages):
        validate_page(p)
        if i:
            require(p['status']!='no_lead','Missing scheduled read')
        if held:
            require(p['status']=='paused','Read after a hold')
        elif p['status']=='paused':
            raise ValueError('Unexplained pause')
        held |= p['status'] in {'blocked','access_barrier'} or p['http'] in DENIED
    require(type(r['held']) is bool and r['held']==held,'Hold flag')
    cost = r['cost']
    shape(cost,' '.join(FIELDS))
    for k in FIELDS:
        integer(cost[k],10)
    require(cost['calls']==cost['fresh']+cost['reuse']+cost['paused'] and
            cost['errors']<=cost['fresh'] and cost['cpu_success']<=cost['cpu'],'Transport or scorer count')


def rederive(rows):
    """Accumulate public rows in reading order, including skipped and failed trials."""
    names = ['search','homepage','plus_one','plus_two','control']
    sets = {k:set() for k in names}
    arms = {k:dict(sample=0,live=0,indexed=0,opened=0,reads=0,statuses=Counter()) for k in names}
    leads = dict(top1=0,top3=0,host3=0,exact3=0,safe=0,statuses=Counter())
    nav = dict(any_visible=0,any_pick=0,picks=0,exact=0,held=0)
    cost = Counter(dict.fromkeys(FIELDS,0))
    for r in rows:
        s = r['search']
        leads['top1'] += s['rank']==1
        leads['top3'] += s['rank'] is not None
        leads['host3'] += s['host_rank'] is not None
        leads['exact3'] += s['exact_rank'] is not None
        leads['safe'] += s['safe']
        leads['statuses'][s['status']] += 1
        cost.update(r['cost'])
        nav['any_visible'] += r['links'] > 0
        nav['any_pick'] += bool(r['nav'])
        nav['picks'] += len(r['nav'])
        nav['exact'] += any(p['exact'] for p in r['nav'])
        nav['held'] += r['held']
        route = [r['home']]+[p['page'] for p in r['nav']]
        for k,pages in zip(names,([s['page']],route[:1],route[:2],route,[r['control']])):
            dest = arms[k]
            dest['sample'] += 1
            dest['opened'] += max(p['blocks'] for p in pages) > 0
            dest['indexed'] += any(p['indexed'] for p in pages)
            if any(p['live'] for p in pages):
                sets[k].add(r['id'])
                dest['live'] += 1
            for p in pages:
                dest['statuses'][p['status']] += 1
                dest['reads'] += p['status'] not in {'no_lead','paused'}
    paired = {}
    for first, second in ((0,1),(0,3),(1,3),(3,4),(0,4)):
        a,b = names[first],names[second]
        diffs = Counter((r['id'] in sets[a],r['id'] in sets[b]) for r in rows)
        paired[a+'_to_'+b] = dict(gains=diffs[False,True],losses=diffs[True,False],both=diffs[True,True])
    return dict(questions=len(rows),answers_tested=0,leads=leads,navigation=nav,arms=arms,paired=paired,cost=cost)


def visibility(rows, data):
    shape(data,'rows all supported_controls')
    require(len(data['rows'])==len(rows),'Incomplete visibility rows')
    accum = {'all':Counter(),'supported_controls':Counter()}
    for r,d in zip(rows,data['rows'],strict=True):
        shape(d,'id parser_links parser_host_links partial parser_exact parser_labeled parser_overlap '
                'shown_exact_rank shown_overlap provider_responses provider_rows provider_exact '
                'provider_host search_exact_rank search_host_rank')
        require(r['id']==d['id'],'Visibility order')
        integer(d['parser_links'],2000,r['links'])
        integer(d['parser_host_links'],d['parser_links'])
        integer(d['provider_responses'],3)
        integer(d['provider_rows'],28)
        for k in ('partial','parser_exact','parser_labeled','parser_overlap','shown_overlap',
                  'provider_exact','provider_host'):
            require(type(d[k]) is bool,'Expected visibility flag')
        require((d['parser_links']>r['links'])==d['partial'],'Truncation flag')
        require(d['parser_overlap']<=d['parser_labeled']<=d['parser_exact']<=bool(d['parser_host_links']),
                'Inconsistent extracted link counts')
        if d['shown_exact_rank'] is not None:
            integer(d['shown_exact_rank'],r['links'],1)
            require(d['parser_exact'],'Visible URL absent from parsed link list')
        if d['shown_overlap']:
            require(d['parser_overlap'] and d['shown_exact_rank'],'Invalid label match')
        selected = any(p['exact'] for p in r['nav'])
        if selected:
            require(d['shown_overlap'],'Selected exact reference not presented')
        require(d['provider_exact']<=d['provider_host']<=bool(d['provider_rows']),'Provider URL flags')
        for attr in ('exact','host'):
            rank=d['search_'+attr+'_rank']
            if rank is not None:
                integer(rank,r['search']['hits'],1)
                require(d['provider_'+attr],'Search result missing in provider rows')
            require(r['search'][attr+'_rank']==(rank if rank and rank<=3 else None),'Top-three rank')
        values=dict(n=1,links_total=d['parser_links'],links_host=d['parser_host_links'],links_shown=r['links'],
                    truncated=d['partial'],parser_exact=d['parser_exact'],parser_labeled=d['parser_labeled'],
                    parser_overlap=d['parser_overlap'],shown_exact=bool(d['shown_exact_rank']),
                    shown_overlap=d['shown_overlap'],picked_exact=selected,provider_responses=d['provider_responses'],
                    provider_rows=d['provider_rows'],provider_exact=d['provider_exact'],provider_host=d['provider_host'],
                    search_rows=r['search']['hits'],search_exact=bool(d['search_exact_rank']),
                    search_host=bool(d['search_host_rank']),search_exact3=bool(r['search']['exact_rank']),
                    search_host3=bool(r['search']['host_rank']))
        accum['all'].update(values)
        if r['control']['live']:
            accum['supported_controls'].update(values)
    for group,counters in accum.items():
        require(encoded(counters)==encoded(data[group]),'Post-hoc visibility counts')
    require(sha256(encoded(data).encode()).hexdigest()==VISIBILITY_SHA256,'Visibility data changed')


def verify(doc):
    shape(doc,'version rows aggregate seconds held_indexes pins posthoc')
    doc = doc.copy()
    detail = doc.pop('posthoc')
    require(type(doc['version']) is int and doc['version']==1,'Version')
    require(type(doc['seconds']) in (float,int) and 0<doc['seconds']<=575,'Run budget')
    require(isinstance(doc['held_indexes'],list) and
            set(doc['held_indexes']) <= {'puri.li','api.mwmbl.org','www.bing.com','en.wikipedia.org'},
            'Unrecognized index')
    shape(doc['pins'],'frozen capture packets')
    require(all(re.fullmatch('[0-9a-f]{64}',h) for h in doc['pins'].values()),'Invalid provenance hash')
    rows = doc['rows']
    require([r['id'] for r in rows]==[f'p{i:02}' for i in range(1,13)],'Sample accounting')
    require(len({r['host'] for r in rows})==len({r['query'] for r in rows})==12,'Repeated case')
    require(Counter(r['group'] for r in rows)==dict(transit=3,culture=3,wildlife=3,local=3),'Case balance')
    for r in rows:
        validate_row(r)
    aggregate = rederive(rows)
    require(encoded(aggregate)==encoded(doc['aggregate']),'Aggregate differs from per-question flags')
    source = encoded({k:v for k,v in doc.items() if k!='aggregate'}).encode()
    require(sha256(source).hexdigest()==OBSERVATIONS_SHA256,'Public observations differ from captured release')
    visibility(rows,detail)
    return aggregate


if __name__ == '__main__':
    if len(sys.argv)>2:
        raise SystemExit('Expected at most one file path.')
    file = Path(sys.argv[1]) if len(sys.argv)==2 else Path(__file__).with_name('summary.json')
    result = verify(json.loads(file.read_bytes()))
    print('Verified 12 public rows, paired counts and post-hoc visibility. No source text or network access used.')
    print(json.dumps({k:v['live'] for k,v in result['arms'].items()},sort_keys=True))
