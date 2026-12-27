"""Development diagnostics only. No tuning labels, no new blind or teacher runs."""
from fractions import Fraction as F
from itertools import permutations,product
def examples():
    rows=[]
    def witness(project,category,observation,check,keep,transfer):
        rows.append(dict(project=project,category=category,observation=observation,check=check,retain=keep,contrast=transfer))
    ids=[(r,day)for r,day in ((30,2),(70,3))]
    rain,clear=[r*day for r,day in ids]
    assert (rain,clear)==(60,210)and F(rain//5,rain//5+clear//10)==F(4,11)
    assert F(2*2,2*2+3)==F(4,7)
    witness('courier','reasoning','Both A and D report 4/11 with false five-day counts.',
            'The cycle has 60 rainy and 210 clear parcels. Smudges are 12 and 21. Multiplying both counts by the same wrong factor preserves the ratio.',
            'The choice of parcel-weighting was correct.',
            'Use indivisible fixed exceptions per cycle to break the scaling shortcut. Reverse the sampling unit in a matched case.')
    pairs=list(product([1,1,1,0],[1,0,0,0]))
    assert sum(not a and not b for a,b in pairs)==3
    assert (9+1+3+1)!=16
    witness('beacon','reasoning','D returns the right conditional fraction but lists four event counts summing to 14/16.',
            'The four counts out of 16 are 9, 1, 3, 3. In particular neither is (1/4)(3/4).',
            'Credit the correct 5/26 result separately.',
            'Vary the tie procedure and the outcome requested. Check normalization and the direction of comparisons.')
    spans={'P':(4,6,3),'Q':(2,5,6),'R':(5,12,4),'S':(3,8,2)}
    def score(p):
        cost=t=0
        for k in p:
            d,end,w=spans[k];t+=d
            cost+=max(0,t-end)*w
        return cost
    jobs=sorted((score(p),''.join(p))for p in permutations(spans)if p.index('R')<p.index('S'))
    assert len(jobs)==12 and jobs[0]==(12,'QPRS') and jobs[1][0]>12
    assert any(x=='RSPQ' for _,x in jobs)
    witness('kiln','reasoning','D says S must always be last after finding the optimum.',
            'RSPQ is feasible, so S can finish second. Enumerating all 12 permitted orders independently gives one optimum QPRS for 12 points.',
            'Retain the valid schedule and cost. Two other attempts exhausted their cap.',
            'Ask for a feasible answer versus a proof of optimality. Include an instance in which another schedule ties.')
    assert 80+60>90+30 and round((520+210-45)/70,2)==9.79
    witness('pavilion','support','C and D claim the winning room had shorter total running time.',
            'West ran 140 minutes versus East at 120. West had fewer available seat-hours because its capacity was lower.',
            'Retain both rate calculations.',
            'Keep totals fixed but swap the capacity and duration effects. Verify each explanation against the table.')
    assert sum([4,6,2])==sum([4,2,5,1])==12 and sum([9,14,5])==sum([9,5,12,2])==28
    witness('residency','support','B calls a tied result unique. A and C propose an invalid alternative for the smaller hall.',
            'ABD and ADEF each yield 28 in 12 units. BDF violates the requirement for A.',
            'Studio makes a justified choice between valid tied results.',
            'Vary one exhibit score or an implication. Ask for a single recommendation versus all optima.')
    witness('pantry','reasoning','Both A and D group child rows per receipt and stop before the requested vendor level.',
            'Vendor Pine has two receipts. The expected row is Pine 17. Individual values 8 and 9 are not the requested report.',
            'Aggregate child data before combining to prevent many-to-many duplication.',
            'Use a different schema, equal-valued transactions, multiple parents per group and one zero group. Contrast per invoice with per supplier.')
    witness('shifts','host','D sends a good query to the right file and receives an informational refusal.',
            'The submitted SQL passes two databases, but the project lacks the requested file.',
            'Keep the model’s explicit disclosure that saving failed.',
            'Distinguish a non-mutating query from a no-file instruction. Test interrupted, quoted and revoked requests independently.')
    witness('tidepool','retrieval','C substitutes a reference plot when the study plot record is missing.',
            'The overlapping intervals permit 21.1 to 38.1 percent decline. A 30 percent decline is possible, not guaranteed.',
            'B and D use the correct study plot. C on the encoder case correctly identifies absent calibration.',
            'Vary the neighboring series name and supply or omit an authoritative observation. Require a lookup or a specific gap.')
    return rows
if __name__=='__main__':print(len(examples()),'witnesses')
