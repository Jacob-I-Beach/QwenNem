"""Offline check using only released synthetic data. No GPU, model or network."""
from pathlib import Path
import hashlib,json,re,sys
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent))
import fixtures

def main():
    if not __debug__:raise RuntimeError('Use assertions for the verifier')
    obj=json.loads((p/'measurements.json').read_bytes())
    rows=obj['results']
    raw=fixtures.rebuild()
    a=raw['input-131013-0.txt']
    b=raw['event-input.txt'].replace('\n\nFor Glass',' .\n\nFor Glass')
    c=raw['input-262085-0.txt']
    for case,s in [('A',a),('B',b),('C',c)]:
        assert obj['fixtures'][case]==hashlib.sha256(s.encode()).hexdigest()
    for prefix in ('A','B','clean'):
        for engine in ('daily','ram','study'):
            row=rows[prefix+'-'+engine]
            t=row['calls'];ans=t['q0']['answer'].lower()
            assert t['q0']['input']==131072
            assert row['settings']['cache-ram']=='4096'
            assert t['q0']['cached']==0
            assert abs(row['three']-sum(t[k]['seconds']for k in ('q0','q1','q2')))<.00001
            assert all(row['required_fields'])
            if prefix=='B':
                assert all(k in ans for k in ['copper hall','18:15','78','lv-891','approv'])
                assert '64'in t['q1']['answer']
                assert all(k in t['q2']['answer']for k in ('78','45','SC-39'))
            else:
                assert all(k in ans for k in ['cormorant-783','opal-42','69','ra-592','pending'])
                assert '65' in t['q1']['answer']
                assert all(k in t['q2']['answer']for k in ('69','RA-592','OPAL-42'))
        d,m,v=[rows[prefix+'-'+name]['three'] for name in ('daily','ram','study')]
        print(prefix,'daily, RAM, idle',d,m,v,'seconds')
    for name in ('A','C'):
        q=rows[name+'-study']['calls']['q0']
        tokens=rows['restart-'+name+'-study']['calls']['fresh']
        assert all(rows[name+'-study']['required_fields'])
        assert tokens['cached']+tokens['new']==tokens['input']
        assert tokens['cached']>.95*tokens['input']
        assert q['input']==(131072 if name=='A'else 262144)
        assert rows[name+'-study']['checks']['persist']['events'][-1]==['saved',str(tokens['cached'])]
    assert rows['crash']['checks']['interrupt']['committed_intact']
    f=rows['foreground']['checks']
    assert f['foreground']['prior_intact'] and ['paused','0'] in f['foreground']['events']
    assert f['publish']['committed'] and f['publish']['resumed']
    assert rows['foreground']['calls']['changed']['cached']==0
    assert rows['return']['calls']['pivot']['cached']==0
    assert rows['return']['calls']['again']['cached']>16000
    assert 'LYNX-38' in rows['return']['calls']['back']['answer']
    stats={'plain':0,'quote':0}
    for name,test in obj['lookups'].items():
        record=a if test['project']=='A'else b
        for kind,r in test['runs'].items():
            assert len(test['answer'])==len(r['marks'])
            assert r['cached']>130000
            for (key,place,n),grade in zip(test['answer'],r['marks']):
                lines=[l.lower()for l in record.splitlines() if re.search(r'\b'+re.escape(key.lower())+r'\b',l.lower())]
                assert len(lines)==1 and place.lower() in lines[0] and re.search(rf'\b{n} (parcels|tickets)\b',lines[0]),key
                if grade['place_ok'] and grade['number_ok']:
                    assert any(place.lower() in line.lower() and re.search(rf'\b{n}\b',line) for line in r['reply'].splitlines()) or name=='diagnostic'
                    if name!='diagnostic':stats[kind]+=1
    assert stats == {'plain':24,'quote':24}
    assert all(t['runs']['plain']['seconds'] < t['runs']['quote']['seconds']
               for k,t in obj['lookups'].items() if k != 'diagnostic')
    diagnostic=obj['lookups']['diagnostic']
    [(key,place,n)]=diagnostic['answer']
    assert all(any(key.lower() in r.lower() and place.lower() in r.lower() and
                   re.search(rf'\b{n} parcels\b',r.lower()) for r in source.splitlines())
               for source in (a,c))
    def recovered(answer):
        return place.lower() in answer.lower() and all(
            re.search(rf'\b{v}\b',answer) for v in (n,diagnostic['other']))
    assert not recovered(diagnostic['runs']['plain']['reply'])
    assert recovered(diagnostic['runs']['quote']['reply'])
    for name in ('A-study','A-daily','A-ram','C-study'):
        assert recovered(rows['restart-'+name]['calls']['fresh']['answer']) == (name=='C-study')
    print('Lookup rows, excluding diagnostic',stats)
    assert (p/'index.html').stat().st_size>10000
if __name__=='__main__':main()
