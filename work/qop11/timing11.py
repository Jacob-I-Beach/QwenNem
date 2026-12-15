"""Describe times without converting a cache counterfactual into an actual result."""
from base11 import *
import statistics
def row(r):
    calls=[c for t in r['events']for c in t['calls']]
    first=calls[0]['engine']
    wall=sum(t['wall_s']for t in r['events'])
    initial=first['prefill_ms']/1000
    return dict(seconds=round(wall,4),first_input=first['prompt_tokens'],cached=first['cached_tokens'],first_prefill=round(initial,4),
       residual=round(wall-initial,4),all_prefill=round(sum(c['engine']['prefill_ms']/1000 for c in calls),4),decode=round(sum(c['engine']['decode_ms']/1000 for c in calls),4),
       prior_check_s=r['events'][0]['initial_check_s'],requests=len(calls),generated=sum(c['engine']['completion_tokens']for c in calls))
def compute(sessions,rows):
    result={k:row(x)for k,x in sessions.items()}
    shared=sorted(k[:2]for k in result if k[-1]=='C'and k[:2]!='10'and all(v in rows and rows[v]['completed']for v in [k,k[:2]+'E']))
    def group(a,keep):
        ks=[k for k in result if k[-1]==a and k[:2]in keep]
        end=[rows[k]['after_verified_s']for k in ks if rows[k]['after_verified_s'] is not None]
        sums={label:round(sum(result[k][label]for k in ks),3) for label in ['seconds','first_prefill','residual','all_prefill','decode','prior_check_s','generated']}
        return dict(n=len(ks),**sums,median_after_verified=round(statistics.median(end),3)if end else None,n_verified_times=len(end))
    def pair(keep):return {a:group(a,keep)for a in 'CE'}
    return dict(scope='Actual elapsed from prompt submission to recovered terminal state, question, permission or deadline. Excludes new profile/daemon setup and the preexisting public failure. Residual subtracts only the measured first prefill of each session. It does not control for other cache, token or path differences. Late cancelled calls can outlast the deadline. Final verification delay starts at the next model request with that tool result and includes necessary explanation.',
       sessions=result,all=pair([f'{k:02d}'for k in range(1,10)]),shared_passes=shared,shared_pass_times=pair(shared),
       code=pair(['03','04','08']),test=pair(['01','05','09']),clarification=pair(['02','06','07']))
if __name__=='__main__':save(OUT/'timing.json',compute(read(OUT/'sessions.json'),read(OUT/'grades.json')))
