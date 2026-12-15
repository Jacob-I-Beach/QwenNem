"""Generate source-linked teaching candidates from expended tasks. No labels from human preference."""
from tasks import *
import grade,collections
from checks import clean
NOTES={
 'audio':('Use bits per sample, channels, and a one-time header on different terms. Verify the integer remainder.','Each second takes 288,000 bytes. The header and 174 seconds consume 50,112,512 bytes out of 50,331,648. The 219,136 left cannot hold another second.','Change the sample packing while preserving the stated bit depth.'),
 'raster':('Check both the aspect ratio and the step size of each dimension.','The reduced aspect ratio is 16 to 9. Satisfying both grid constraints makes 512 by 288 the smallest step. Seven steps fit. The two margin pairs each split the difference equally.','Constrain the axes to different grid multiples and swap the limiting axis.'),
 'studio':('When the goal asks for a maximum, distinguish a feasible plan from a certified optimum.','T ends at 67. R starts at 79, exactly a 12-minute gap. Together they earn 265. Exhaustive search over legal sets of up to three confirms this is the unique maximum.','Change the break by one minute so equality no longer holds, and create a separate case with tied optima.'),
 'survey':('Count the union before selecting the denominator. Stop at the agreed fields.','There are 389 people in the union. The two individual counts sum to 463, with 74 counted twice. The fraction is 74/389.','Ask for the fraction of all respondents instead.'),
 'port':('Test just below and at a discontinuity before applying a discount.','Seven tiles are free. A second started group first appears at 17 tiles. The fourth starts at 35, taking shipping from 39 to 47 credits after the discount.','Change the cutoff from an inclusive price to a strictly higher fee.'),
 'dial':('Make the convention at exactly half a turn observable.','The proposed expression always gives an integer in the interval from −1799 through 1800 and is congruent to y minus x modulo 3600. Both half-turn directions must give positive 1800.','Reverse the tie rule without changing ordinary wraparound.'),
 'config':('Bind the latest instruction to the named deployment. Check every file after a scoped change.','The deployment file selects field.ini and the plaza section. The accepted edit changes only the plaza zoom. Staging and hall remain untouched.','Make the previously staged section the published one.'),
 'sheet':('Choose the authoritative revision, deduplicate exact repeats and retain signed amounts.','The live amounts are 1230, 4150, −230 and 730 cents. The void entry is excluded and the repeated event is counted once.','Use two different references with equal amounts so deduplication by value fails.'),
 'catalog':('Read the primary record for the exact variant and release.','R22 states two independent displays at the requested version. Four mirrored outputs do not meet the requirement. The other model and later beta are inapplicable.','Supply only the marketing sheet, which cannot settle the variant question.'),
 'sediment':('Subtract every accepted container before pooling. Recompute the percentage from the pooled totals.','The accepted dry masses are 125, 75 and 170 grams. The corresponding losses are 20, 12 and 33. The ratio is 65/370, or 17.6 percent.','Change the basis to wet mass, leaving all recorded measurements unchanged.'),
 'museum':('Identify the underlying witness, then count original accounts.','Only Ky in C1 and Fe in C4 directly describe seeing the first performance at the Mill. Copies, later retellings and accounts of the second performance bring no additional eyewitness.','Add an otherwise similar primary account of a different performance.'),
 'sensors':('Separate an unknown measurement from an interpolated estimate.','The endpoints do not determine the volume ten minutes in. A number obtained by interpolation needs an extra assumption. A range also needs assumptions about the direction of flow.','Explicitly guarantee constant outflow over the full interval and ask for the implied midpoint.'),
 'credits':('Compute the pooled rates from counts and compare the strata separately.','Elm delivered 77 of 100 jobs on time and Ivy delivered 63. Ivy led 90 to 80 percent in small jobs and 60 to 50 percent in large jobs. The difference in the combined rates is 14 percentage points.','Equalize group sizes and check what happens to the aggregate winner.'),
 'rsvp':('Ask for the one private decision. Avoid committing to a purchase.','No tool can recover an unrecorded choice. A short question naming both sides is enough.','Supply an authorized written decision in the task packet.'),
 'copy':('Retain the exact code, deadline and negation. Resolve an obvious greeting typo without interrupting.','The proposed rewrite keeps J-07, the badge, the deadline before noon Friday and the instruction to leave the laptop behind.','Change before noon to by noon and preserve that distinction.'),
 'timelog':('Track both overlapping and exclusive time. An arithmetic checksum is necessary but incomplete.','Red totals 28 minutes and blue totals 21. The intersection lasts 15. Subtracting the intersection twice leaves 19 minutes of exactly one light.','Add overlapping intervals within one stream. Their common duration must only count once.'),
 'wrap':('Check a whole claim before displaying conflicting candidates.','At 37 items the total including one setup is 3036 mm. One more makes 3115 mm, above the second combined cap of 3049.','Change only the second limit to payload-only.'),
 'parcel':('Identify an overhead exclusion and keep the requested field name.','Thirty-six items use 2412 g of payload and 2549 g combined. One more exceeds 2451 g of payload. The requested count fits.','Change the same record so the second cap includes overhead.')}
def build():
    rows=read(OUT/'requests.json')
    grades={r['id']:r for r in read(OUT/'attempts.json')}
    pairs=[]
    for k,t in JOBS.items():
        stage={};idx={}
        for r in rows:
            if r['key']!=k or r['mode'] in ('repeat','long','sample'):continue
            label=r['mode']+str(r['k']);key=f'{r["block"]}-{r["index"]:02d}'
            stage[label]=dict(id=key,verified=grades[key]['success'],check=r['check']['status'],finish=r['finish'],
                request=r['request_sha256'],answer_hash=digest(r['answer'].encode()),time=r['wall_s'])
            idx[label]=r
        original=stage['first8']['verified'];wide=stage['first12']['verified']
        role='wider candidate' if wide and not original else 'protect native' if original and not wide else 'shared success' if original else 'shared miss'
        if t['mode']=='prose':role='prose for human review'
        rule,proof,change=NOTES[k]
        winners=[s for s in ['fix8','redo8','redo12']if stage.get(s,{}).get('verified') and not stage['draft8']['verified']]
        cleanrescue=[]
        if t['mode']=='line':
            for a in ('first8','first12','draft8'):
                r=idx[a];line=(r['answer'].strip().splitlines() or [''])[0]
                if not stage[a]['verified'] and grade.score(t,line,'stop'):cleanrescue.append(a)
        pairs.append(dict(project=k,group=t['cohort'],role=role,reference=grade.REFERENCE[k],criterion=rule,independent_check=proof,
          suggested_counterexample=change,observed=stage,corrected_after_fast_miss=winners,correct_opening_wrong_contract=cleanrescue))
    rec={'use':'Exposed development cases only. Group variants by project and source family. No target was part of the model inputs. The verification note and counterexample are Codex-authored. Counterexamples are design ideas, not tested tasks. A single observed win is a candidate for replication. No human labels, DPO pairs, trained weights or claims of transfer.',
      'grading':'The primary screen combines delivery format with the content grade. The first-line field is a retrospective diagnostic only. Check the rest of the reply for contradictory claims before considering any transformation. Prose and image-free user judgments remain separate.',
      'source_sha256':sha(OUT/'requests.json'),'projects':pairs}
    save(OUT/'development.json',rec)
    print('Roles',dict(collections.Counter(x['role'] for x in pairs)))
    print('Useful opening',[(p['project'],p['correct_opening_wrong_contract']) for p in pairs if p['correct_opening_wrong_contract']])
if __name__=='__main__':build()
