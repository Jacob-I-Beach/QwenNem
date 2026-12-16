"""Verify captured CPU evidence offline, without the language model, native app or web."""
from pathlib import Path
import hashlib,json,sys
def check(root):
    if not __debug__:raise RuntimeError('Assertions must be enabled.')
    root=Path(root).resolve(strict=True)
    def rd(n):return json.loads((root/n).read_bytes())
    def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
    m=(root/'SHA256SUMS').read_text('utf8').splitlines()
    for line in m:
        h,k=line.split('  ',1)
        assert (root/k).resolve().is_relative_to(root)and sha(k)==h,k
    base=rd('plan.json');d=rd('discovery.json');pages=rd('pages.json');old=rd('old-reader.json')
    assert len(d['pairs'])==len(base['queries'])==12
    for x,(q,w)in zip(d['pairs'],base['queries'],strict=True):
        assert x['query']==q and x['wanted']==w and len(x['feed_hash'])==64
        for t in ['old','candidate']:
            v=x[t];rank=v['first_match']
            assert rank is None or 1<=rank<=v['count']
            assert v['top_six']==(rank is not None and rank<=6)
    a,b=[sum(x[t]['top_six'] for x in d['pairs'])for t in ['old','candidate']]
    assert (a,b)==(1,9)
    assert sum(x['candidate']['top_six']and not x['old']['top_six']for x in d['pairs'])==8
    assert len(pages['standalone'])==3 and len(pages['workbench'])==6
    assert pages['requests']==pages['opened']==len(pages['documents'])==6
    n=0;w=0
    for original,exam,doc in zip(old,base['checks'],pages['documents'],strict=True):
        assert original['url']==exam['url']==doc['url']
        assert original['returned_characters']<=3000 and original['passages']<=5
        assert doc['reached_all']and doc['reopen_without_network']and doc['literal_hits']>0
        assert len(doc['sha256'])==64 and doc['local_windows']>=1
        n+=doc['blocks'];w+=doc['local_windows']
    assert (n,w)==(3148,97)
    assert pages['documents'][1]['verified_table_cell'] and pages['documents'][1]['followed_link']
    assert pages['multi_query']['matched_reference']and pages['multi_query']['opened']==3
    assert rd('citation-example.json')['target'].rstrip('/')=='https://science.nasa.gov/mission/mariner-10'
    x=rd('fixture.json')
    assert not x['reached']and len(x['blocks'])==35 and x['expected']==62
    assert all('62'not in q for q in x['previous'])
    assert all('62'not in x['blocks'][n-1]['text'] for n in x['preview'])
    assert any('Pine is P1'in x['blocks'][n-1]['text']for n in x['lookups'])
    assert any('Visitor / Weekend: 62'in q['text'] and 'P1'in q['text']for q in x['blocks'])
    assert len(set(rd('regression.json')))==33 and rd('ui.json')['hash']==sha('explorer.html')
    assert sum(q['3']for q in rd('static.json')['archived_synthetic_groups'].values())==18
    return dict(files=len(m),search_targets=[a,b],documents=pages['opened'],blocks=n,windows=w,cpu_checks=33,qwen_runs=0)
if __name__=='__main__':print(check(Path(__file__).resolve().parent))
