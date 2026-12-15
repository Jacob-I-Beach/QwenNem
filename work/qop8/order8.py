"""Repair only the six early bootstrap excerpts. The research copy is immutable."""
from base8 import *
import bank8,sourcecheck8,sqlite3,contextlib,tempfile,urllib.parse
from online8 import public_sources
def assemble(link,pieces,keys):
    # The reader returns relevance-selected excerpts in source order, sometimes overlapping.
    # Keep the best relevant passage intact. Anchor it to its own section, not another passage.
    matched=[p for p in pieces if all(k.lower() in p.lower() for k in keys)]
    assert matched
    body=matched[0]
    frag=urllib.parse.urlsplit(link).fragment
    if frag:
        first=pieces[0]
        hdr=first.split('¶',1)[0].strip()
        assert '¶' in first and frag in hdr.replace(' ','') and len(hdr)<210
        if first!=body:
            if body.startswith(hdr):pass
            elif '¶' in body and frag in body.split('¶',1)[0].replace(' ',''):pass
            else:
                assert len(hdr)+len(body)+7<=650
                body=hdr+' […] '+body
    body=' '.join(body.split())
    assert len(body)<=650 and all(w.lower() in body.lower() for w in keys)
    return body
def confirm(n,record):
    if n==2:assert record.index('sumprod') < record.index('3.12')
    if n==3:assert record.index('batched') < record.index('3.12') < record.index('3.13') < record.rindex('strict')
def audit(folder):
    queries=[('read_source',dict(url=u,focus=q,offline_only=True)) for u,_,q,_ in bank8.SEEDS]
    replies=sourcecheck8.call(TRIAL/'online8.py',folder,queries,offline=True)
    ids=[]
    for n,(rep,(u,_,q,keys)) in enumerate(zip(replies,bank8.SEEDS,strict=True)):
        row=rep['results'][0]
        assert rep['status']=='snapshot' and not rep['live_verified'] and rep['availability']=='offline_only' and row['url']==u
        fragment=row['excerpt']
        assert all(w.lower() in fragment.lower() for w in keys)
        confirm(n,fragment)
        ids.append((u,bank8.hashof(fragment),row['retrieved_utc']))
    return ids
def checked():
    design=read(OUT/'design.json')
    initial=H/'starting.sqlite3'
    assert sha(initial)==design['library']
    expected=read(OUT/'seed-sources.json')
    dbname='public-references.sqlite3'
    path=TRIAL/'trial-profile'/dbname
    backup=H/'prior'/dbname
    assert sha(path)==sha(initial) and not backup.exists()
    cases=[]
    for n,(u,title,focus,keys) in enumerate(bank8.SEEDS):
        r=public_sources.read(u,focus)
        assert r['url']==u and expected[n]['url']==u and r['status']=='passages'
        part=assemble(u,r['passages'],keys)
        confirm(n,part)
        cases.append((u,part,r['retrieved_utc'],expected[n]['passage_sha256']))
    def rewrite(db):
        for u,body,stamp,old in cases:
            before=db.execute('SELECT rowid,body FROM leaf WHERE url=?',(u,)).fetchall()
            assert len(before)==1 and bank8.hashof(before[0][1])==old
            db.execute('UPDATE leaf SET body=?,stamp=?,signature=? WHERE rowid=?',(body,stamp,bank8.hashof(u+'\n'+body),before[0][0]))
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    answers=[(u,bank8.hashof(b),s) for u,b,s,_ in cases]
    with tempfile.TemporaryDirectory()as tmp:
        temp=Path(tmp)
        (temp/dbname).write_bytes(initial.read_bytes())
        with contextlib.closing(sqlite3.connect(temp/dbname))as db,db:rewrite(db)
        assert audit(temp)==answers
    with contextlib.closing(sqlite3.connect(path))as db:
        with contextlib.closing(sqlite3.connect(backup))as back:db.backup(back)
        with db:
            db.execute('BEGIN IMMEDIATE')
            assert sha(path)==sha(initial)
            rewrite(db)
    assert audit(path.parent)==answers
    receipt=dict(created=now(),script=sha(H/'order8.py'),installed_reader=sha(TRIAL/'online8.py'),initial=sha(initial),after=sha(path),
       entries=[dict(url=u,hash=h,stamp=s)for u,h,s in answers],installed_offline_reads=len(answers),version_order=['math.sumprod','itertools.batched'],
       change='The bootstrap builder had concatenated ranked excerpts. Keep one matching passage and its own heading when needed, with a gap marker. Refresh timestamps recorded from actual public reads. Ordinary later online reads already store separate passages. The six seed rows alone changed, after scoring.')
    save(OUT/'seed-repair.json',receipt)
    print('Initial source and deployed service checked. All six local results and both version sequences verified.')
if __name__=='__main__':checked()
