"""Pre-delivery tests unrelated to the model's own score. CPU only."""
import random,itertools,json,time,statistics
from certify import schedule,overlap
def brute(rows,limit,pause):
    valid=[]
    for size in range(0,min(len(rows),limit)+1):
        for s in itertools.combinations(sorted(rows,key=lambda x:x[1]),size):
            if all(a[2]+pause<=b[1]for a,b in zip(s,s[1:])):
                valid.append((sum(a[3]for a in s),tuple(a[0]for a in s)))
    return valid
def run():
    rng=random.Random(713847);counts={};durations=[]
    for trial in range(500):
        rows=[(f't{i}',a:=rng.randrange(-10,60),a+rng.randrange(1,24),rng.randrange(0,19)) for i in range(rng.randrange(10))]
        pause=rng.randrange(6);limit=rng.randrange(6);valid=brute(rows,limit,pause)
        best=max(valid)[0]
        t=time.perf_counter();solution=schedule(rows,limit,pause);durations.append((time.perf_counter()-t)*1e6)
        assert (solution['best_fee'],tuple(solution['one_optimum'])) in valid and solution['best_fee']==best
        assert schedule(list(reversed(rows)),limit,pause)==solution
        for value,ids in valid:
            status=schedule(rows,limit,pause,(ids,value))['decision']
            assert (status=='optimal')==(value==best) and status in ('optimal','dominated')
            counts[status]=counts.get(status,0)+1
            assert schedule(rows,limit,pause,(ids,value+1))['decision']=='fee mismatch'
        if rows:assert schedule(rows,limit,pause,([rows[0][0]]*2,0))['decision']=='infeasible'
    for test in range(1500):
        groups=[[(a:=rng.randrange(-6,60),a+rng.randrange(1,20))for i in range(rng.randrange(9))]for _ in range(2)]
        x,y=({i for a,b in group for i in range(a,b)}for group in groups)
        assert overlap(*groups)==(len(x^y),len(x&y))
        assert overlap(groups[1]*2,groups[0])==overlap(*groups)
    invalid=[lambda:overlap([(5,5)],[]),lambda:overlap([(0,True)],[]),lambda:overlap([(2,1)],[(1,2)]),
      lambda:schedule([('X',0,1,1)]*2,1,0),lambda:schedule([('X',1,1,10)],1,0),lambda:schedule([],1,-1),
      lambda:schedule([],False,1),lambda:schedule([('X',-1,1,-10)],1,0)]
    for f in invalid:
        try:f()
        except ValueError:continue
        raise AssertionError('failed to reject an invalid input')
    q=[('A',0,3,12),('B',5,7,9),('C',0,6,21)]
    for v in (['A','B'],['C']):assert schedule(q,2,2,(v,21))['decision']=='optimal'
    assert schedule(q,2,3,(['A','B'],21))['decision']=='infeasible'
    return dict(kind='Post-hoc CPU software checks. No new student jobs.',seed=713847,schedules=500,valid_proposals=counts,
      correlated_fee_mutations=sum(counts.values()),interval_pairs=1500,invalid_input_checks=len(invalid),tie_alternatives=2,
      timing_median_solver_us=round(statistics.median(durations),2))
if __name__=='__main__':print(json.dumps(run(),indent=2))
