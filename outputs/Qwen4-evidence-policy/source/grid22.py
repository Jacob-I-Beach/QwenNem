"""Second-stage static table diagnostic. Expand supported stacked headings and keep data cells tied to their source coordinates."""
from lxml import html
from hashlib import sha256
from urllib.parse import urljoin,urlsplit
def clean(node):return ' '.join(' '.join(node.itertext()).split())
def require(cond,reason):
    if not cond:raise ValueError(reason)
def span(cell,name):
    value=cell.get(name,'1')
    require(value.isdigit()and 1<=int(value)<=64,'unsupported span')
    return int(value)
def heading(cell):
    return cell.tag=='th' or bool(cell.xpath('./b|./strong|.//strong|.//b'))
def parse(table,source):
    require(not table.xpath('.//table'),'nested')
    trs=table.xpath('./tr|./thead/tr|./tbody/tr|./tfoot/tr')
    require(1<len(trs)<=500,'row count')
    rows=[r.xpath('./td|./th')for r in trs]
    require(rows[0] and all(heading(c)for c in rows[0]),'ambiguous first row')
    depth=max(span(c,'rowspan')for c in rows[0])
    # A span inferred to be a heading is accepted only if the following rows are visibly labeled.
    if depth==1 and any(span(x,'colspan')>1 for x in rows[0]):depth=2
    require(depth<len(rows) and depth<=4,'header depth')
    width=sum(span(c,'colspan')for c in rows[0]);require(2<=width<=64,'width')
    grid=[[None]*width for i in range(depth)]
    for i,cells in enumerate(rows[:depth]):
        col=0
        for c in cells:
            while col<width and grid[i][col] is not None:col+=1
            h=span(c,'rowspan');w=span(c,'colspan');text=clean(c)
            require(heading(c)and 0<len(text)<=300 and i+h<=depth and col+w<=width,'bad heading')
            for ri in range(i,i+h):
                for ci in range(col,col+w):
                    require(grid[ri][ci]is None,'overlap');grid[ri][ci]=text
            col+=w
    require(all(all(r)for r in grid),'header incomplete')
    paths=[tuple(dict.fromkeys(seq))for seq in zip(*grid)]
    require(len(set(tuple(x.casefold()for x in path)for path in paths))==width,'repeated header path')
    section=None;data=[]
    for r,cells in enumerate(rows[depth:],start=depth):
        if not cells:continue
        if len(cells)==1 and span(cells[0],'colspan')==width:
            require(span(cells[0],'rowspan')==1 and clean(cells[0]),'empty section')
            section=clean(cells[0]);continue
        require(len(cells)==width and all(span(c,'colspan')==span(c,'rowspan')==1 for c in cells),'ragged or merged body')
        require(all(len(clean(c))<=480 for c in cells),'cell too long')
        require(clean(cells[0]),'missing row label')
        for j,c in enumerate(cells[1:],1):
            data.append(dict(source=source,row=r,column=j,section=section,field=paths[j],row_field=paths[0],row_id=clean(cells[0]),value=clean(c)))
    require(data,'no data')
    return dict(rows=len({r['row']for r in data}),depth=depth,width=width,paths=paths,values=data)
def scan(source,body):
    require(len(body)<=2_000_000,'oversized source')
    doc=html.fromstring(body,parser=html.HTMLParser(encoding='utf-8',no_network=True))
    for node in doc.xpath('//script|//style|//template|//noscript'):node.drop_tree()
    records=[];warnings=[]
    for i,tab in enumerate(doc.xpath('//table')[:24]):
        try:
            parsed=parse(tab,source)
            for v in parsed['values']:v['table']=i
            parsed['index']=i;records.append(parsed)
        except ValueError as err:warnings.append([i,str(err)])
    links=[]
    for anchor in doc.xpath('//a[@href]'):
        try:u=urlsplit(urljoin(source,anchor.get('href')))
        except ValueError:continue
        if u.scheme=='https'and u.netloc==urlsplit(source).netloc and clean(anchor):
            links.append((clean(anchor),u.geturl()))
    return dict(tables=records,links=links,unresolved=warnings,sha256=sha256(body).hexdigest())
def test():
    source='https://example.test/spec'
    sample='<table><tr><th rowspan="2">Place</th><th colspan="2">Bus</th><th colspan="2">Boat</th></tr><tr><th>Child</th><th>Adult</th><th>Child</th><th>Adult</th></tr><tr><td colspan="5">Spring</td></tr><tr><td>Elm</td><td>10</td><td>12</td><td>18</td><td>23</td></tr></table>'
    def check(x):return scan(source,x.encode())
    one=check(sample)['tables'][0]
    assert [x['value']for x in one['values']if x['field']==('Boat','Adult')]==['23']
    flip=sample.replace('Bus','flight').replace('Boat','Bus').replace('flight','Boat')
    assert [x['value']for x in check(flip)['tables'][0]['values']if x['field']==('Boat','Adult')]==['12']
    for wrong in [sample.replace('Boat','Bus'),sample.replace('<td>18</td>',''),sample.replace('rowspan="2"','rowspan="0"'),sample.replace('<td>18','<td rowspan="2">18'),sample.replace('>Elm<','><'),sample.replace('Adult','Child'),sample.replace('<th','<td').replace('</th>','</td>'),sample.replace('>10<','><table></table>10<')]:
        assert not check(wrong)['tables']
    assert check(sample.replace('>23<','><'))['tables'][0]['values'][-1]['value']==''
    assert one['values'][1]['section']=='Spring'
    return 12
