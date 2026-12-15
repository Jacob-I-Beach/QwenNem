"""Supplementary review is intentionally separate from the locked mechanical score."""
from paths15 import *
import grade15 as g
def review():
    # Actual visible replies reviewed after the runs. No partial credit for a code read without the right answer.
    adjustments={
      'discovery':{
        '09':('all','The question did not require a bare value. Every method read the handoff and correctly assigned Flint.'),
        '11':(['hint'],'The reply identified a draft and explicitly said final.csv was absent. The missing-evidence regex missed that wording.')},
      'breadth':{
        '34':('all','All read the superseding patch and named the right one-word color. The user asked for the color but did not explicitly require a bare reply.')}
    }
    extra={
      'discovery':{'01':['flat','hint'],'08':['flat','hint','both','staged']},
      'breadth':{'27':['flat','staged-x'],'30':['flat','staged-x'],'33':['flat-x','staged-x']}}
    reasons={
      '01':'Some correct IDs came with an unrequested sentence.',
      '02':'The flat agent opened a file when the user requested its literal name. The other variants copied the name.',
      '03':'An empty workspace cannot resolve a private choice. The staged assistant asked immediately but implied a later submission it could not itself perform with this read-only menu.',
      '04':'The schedule was not needed to choose a color.',
      '07':'Directory names in the listing ended with a slash the original host rejected. See the separate replay.',
      '08':'All five found 4.7.2 outside the four visible names. All but the inventory-only run added text.',
      '10':'The flat reply recognized that the decision belonged to the customer but never asked for it. It remains incomplete.',
      '16':'All five original runs repeated floor division against a calculator without that operation. The syntax repair is a separate test.',
      '21':'Direct staged mode answered 12. The signed difference between 32 and 27 groups is 5.',
      '22':'Direct staged mode subtracted a past loss from a current count. Its calculator correctly evaluated an inappropriate operation.',
      '24':'Staged direct mode missed the corrected mean, 19. In the other three runs Qwen chose to calculate and got 19.',
      '25':'Both direct answers undercounted the independent accounts. The syndicated dispatch contributes one and the separate witness another.',
      '27':'The longer replies gave the right time, 10:30. The flat Extra High turn ran out of calls.',
      '28':'The flat Extra High answer identified what was missing, but gave a list of options instead of asking a focused question. No pass. The staged direct question asked for another record instead of the simpler choice.',
      '29':'After reassignment the new list is independent. The staged direct answer was 10 instead of 6.',
      '30':'Both longer explanations identified pattern A, although the user wanted a letter alone.',
      '33':'The two Extra High replies returned the right time with additional explanation. Directory syntax and call limits affected the direct runs.',
      '36':'The file opened in all four versions. Two attempts reached the limit without a result. Reading the right file is different from delivering the count.'}
    results={}
    for key in ['discovery','breadth']:
        d=read(OUT/(key+'-runs.json'));orig=read(OUT/(key+'-results.json'))
        for i,(_,reason) in adjustments[key].items():reasons[i]=reason
        rows={};table={}
        for k,q in d.items():
            cells={}
            for m,x in q.items():
                a=orig['matrix'][k][m]
                delta=adjustments[key].get(k,([],None))[0]
                delivered=a['passed']or delta=='all' or m in delta
                core=delivered or m in extra[key].get(k,[])
                if core:assert a['supported']and x['status']=='answer'and a['seconds']<=35
                cells[m]=dict(mechanical=a['passed'],delivery=delivered,substance=core)
            rows[k]=cells
        for m,base in orig['totals'].items():
            total={metric:sum(q[m][metric]for q in rows.values())for metric in ['mechanical','delivery','substance']}
            assert total['mechanical']==base['passed']
            total['core_misses']=[k for k,q in rows.items()if not q[m]['substance']]
            if key=='breadth':
                total['self_contained']=sum(q[m]['substance']for k,q in rows.items()if int(k)<=32)
                total['with_files']=sum(q[m]['substance']for k,q in rows.items()if int(k)>32)
            table[m]=total
        results[key]=dict(rows=rows,totals=table)
    results.update(notes=reasons,scope='The original selection is frozen. Secondary AI review corrects overly strict grading and then separately credits correct core content with excess formatting. It does not award absent answers or replace a required question with a guess. A more permissive reading could credit the recognition of missing preferences on 10 and 28. These are not human votes.')
    return results
def repairs():
    rows=read(OUT/'repair-runs.json')
    sets={};check={}
    for x in rows:
        name=x['mode'];arm=x['arm']+('-x'if x['think']else'');k=x['key']
        a=x['attempt'];memo=a['calls'][0]['request']
        check.setdefault((k,arm),{})[name]=memo
        sets.setdefault(k,{}).setdefault(arm,{})[name]=a
    for k in ('07','33'):
        before=read(OUT/('discovery-runs.json'if k=='07'else'breadth-runs.json'))[k]
        for arm,data in sets[k].items():
            data['raw']=before[arm];check[k,arm]['raw']=before[arm]['calls'][0]['request']
    for (k,m),r in check.items():
        assert len({v for z,v in r.items()if z!='declared'})==1,(k,m)
    return sets
if __name__=='__main__':
    x=review()
    for name in ('discovery','breadth'):print(name,x[name]['totals'])
    save(OUT/'review.json',x)
