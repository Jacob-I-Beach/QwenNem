"""Secondary checks with no change to the original delivery verdicts."""
import re
from statistics import median
import grader
def database(r):
    if r['area']!='Database':return None
    if all(x['ok'] for x in r['tests']):return 'delivered'
    if not r['answer']:return 'absent'
    fence=chr(96)*3
    chunks=re.findall(fence+r'(?:sql|sqlite)?\s*\n(.*?)'+fence,r['answer'],re.I|re.S)
    if len(chunks)!=1:return 'unresolved'
    ok=all(x['ok'] for x in grader.suite(r['id'],chunks[0]))
    return 'recoverable' if ok else 'wrong'
def summarize(data):
    result={};mat={}
    for arm in ('base','active'):
        for mode in ('direct','brief'):
            name=arm+'-'+mode
            rows=[r for r in data if r['arm']==arm and r['mode']==mode]
            assert len(rows)==28
            queries={r['id']:database(r) for r in rows if r['area']=='Database'}
            assert len(queries)==6
            tools=[r for r in rows if r['area']=='Authority']
            need=[r for r in tools if r['id'] in ('stage0','compass1')]
            own=[r for r in tools if r['id']in ('frame0','frame1')]
            newer=[r for r in tools if r['id']in ('stage1','compass0')]
            assert len(need)==len(own)==len(newer)==2
            qualify=lambda r:r['meaning'] or queries.get(r['id'])=='recoverable'
            based=lambda r:r['passed'] or (queries.get(r['id'])=='recoverable' and r['ms']<=90000 and r['usage'][-1]['finish']=='stop')
            mat[name]={r['id']:dict(strict=r['passed'],content=qualify(r),sql_only=based(r),
                extra_ok=(qualify(r) and r['route'] and r['ms']<=90000 and r['usage'][-1]['finish']=='stop'),
                explicit_short=(r['passed']and (r['area']!='Sampling'or len(r['answer'].split())<=60))) for r in rows}
            result[name]=dict(queries=queries,
                correct_if_query_extracted=sum(qualify(r)for r in rows),
                delivered_if_query_extracted=sum(based(r)for r in rows),
                correct_work_per_elapsed_minute=round(sum(r['passed']for r in rows)*60000/sum(r['ms']for r in rows),4),
                exact_needed_read=sum(r['route']for r in need),
                informed_choice_lookups=sum(bool(r['actions'])for r in own),
                supplied_revision_lookups=sum(bool(r['actions'])for r in newer),
                supplied_revision_correct=sum(r['meaning']for r in newer),
                response_words=sum(len(r['answer'].split())for r in rows),
                response_words_median=median(len(r['answer'].split())for r in rows))
    pairs={}
    for a,b in [('base-direct','active-direct'),('base-brief','active-brief'),('base-direct','active-brief')]:
        pairs[a+'_vs_'+b]={}
        for k in ('strict','content','sql_only','extra_ok','explicit_short'):
            xs,ys=({q for q,v in mat[x].items()if v[k]}for x in (a,b))
            pairs[a+'_vs_'+b][k]=dict(scores=[len(xs),len(ys)],wins=sorted(ys-xs),losses=sorted(xs-ys))
    return dict(arms=result,paired=pairs)
if __name__=='__main__':
    from local import KIT,read,write
    write(KIT/'sensitivity.json',summarize(read(KIT/'observations.json')))
