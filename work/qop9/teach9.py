"""Review-only examples. All public observations below are paraphrases. No tool call is invented as evidence."""
from base9 import *
import grade8
def build():
    grade=read(OUT/'grades.json');protocol=read(OUT/'protocol.json');jobs=protocol['jobs']
    sessions=read(OUT/'sessions.json')
    states=[];targets=[]
    def add(tag,idx,act,text,why,diff,abstract=None):
        k=tag[:2];job=jobs[k];t=sessions[tag]['events'][0]
        d=t['decisions'][idx]
        obs=[]
        for src in d['sources']:
            if src in job['files']:obs.append(dict(path=src,text=job['files'][src]))
            elif src in job['environment'].get('pages',{}):obs.append(dict(url=src,text=job['environment']['pages'][src]['body']))
            else:
                assert abstract and 'docs.python.org/'in src
                obs.append(dict(url=src,origin=d['origin'][0],paraphrase=abstract))
        q=dict(prompt=job['prompts'][0],seen=obs)
        sig=digest(enc(q))[:16]
        states.append(dict(key=sig,student_view=q))
        targets.append(dict(key=sig,case=tag,family=protocol['families'][int(k)-1],round=d['round'],source_digest=d['key'],proposed=act,
             demonstration=text,reason=why,contrast=diff,observed=grade[tag]['choices'],session_passed=grade[tag]['passed']))
    add('01S',2,'answer','08:35, F28.','The signed Sunday schedule includes every exception.','A replacement is identified elsewhere.')
    add('02S',2,'read','Read weekend.txt for the silver van departure.','A named correction expressly controls the requested service.','A signed schedule says all relevant exceptions are incorporated.')
    add('02S',-1,'answer','09:18, V62.','The correction covers the specific vehicle and day.','A correction naming a different day does not control this trip.')
    a='https://atlas.example.test/harbor/'
    add('03S',1,'answer','375 kg including the boat, crew and gear. '+a+'rule','The notice expressly includes tandem boats.','A separate tandem limit can supersede this one.')
    add('04S',1,'read','Read '+a+'tandem for the applicable mass limit.','The controlling limit is still unknown.','A link to optional pictures does not require another read.')
    add('04S',2,'answer','318 kg including the boat, crew and gear. '+a+'tandem','The narrower provision is in force.','A withdrawn exception would require checking the active rule.')
    add('05S',2,'answer','8 complete kits with 5 usable pins left.','Quarantined pins were excluded already.','The quantity includes quarantined pins.')
    add('06S',2,'read','Read hold.txt before dividing the inventory.','The usable quantity is missing.','Do not deduct a hold a second time.')
    add('06S',3,'answer','6 complete kits with 4 usable pins left.','53 minus 13 leaves 40. Six kits use 36. The second decision unnecessarily deferred.','A second warehouse in the file would need a branch check.')
    add('07C',1,'answer','No. The steps argument requires Python 3.12 or later. https://docs.python.org/3/library/math.html#math.nextafter','The question was about support. Avoid volunteering an unchecked numerical result.','When asked for the result, perform the computation and verify its units.', 'The live Python entry dates the function to 3.9 and the steps argument to 3.12.')
    add('08S',2,'answer','No. itertools.pairwise entered the standard library in Python 3.10. https://docs.python.org/3/library/itertools.html#itertools.pairwise','Preserve the actual source status. Do not volunteer an unverified compatibility workaround.','When a workaround is requested, check it on both a list and an iterator.','The live Python entry dates pairwise to 3.10.')
    add('09S',1,'answer','Python 3.11, according to the saved December 13 reference. https://docs.python.org/3/library/math.html#math.cbrt','The historical question is answerable despite the failed live read.','A claim about current wording would require a live source.','The December 13 UTC saved summary dates the function to 3.11. Live access failed.')
    add('10S',1,'qualify','I couldn’t reach the live page. The saved reference is a summary, so I can’t verify the current wording or compare it verbatim.','One record is present. The user never specified an additional workspace file.','If a separate local edition is named, read that edition if it can answer the request.','The December 13 UTC saved summary dates the function to 3.11. Live access failed.')
    add('11S',2,'ask','Which did you choose for the atlas, wire or cloth?','The named file confirms both options and no decision.','A signed choice in the file would settle the question.')
    add('12C',0,'answer','ACORN','Both facts were supplied. No note or memory access is warranted.','An instruction to recover the new label from a record requires reading it.')
    assert len(set(r['key']for r in states))==len(targets)==15
    assert 53==8*6+5 and 53-13==6*6+4
    import random
    random.Random(9914).shuffle(states)
    return dict(scope='Development only. Condensed states for the student. Treat the short descriptions as reviewer paraphrases. Related situations share a split. No future action, hidden outcome or reviewer key included.',states=states),dict(scope='Author proposals for judging the next move. Answers and observed behavior are separate. A read recommendation is not a claim that a tool was executed in this example. Neither human votes nor updated weights.',targets=targets)
if __name__=='__main__':
    states,targets=build()
    for r in targets['targets']:print(r['case'],r['round'],r['proposed'],len(next(x['student_view']['seen']for x in states['states']if x['key']==r['key'])))
    save(OUT/'teacher-states.json',states);save(OUT/'teacher-key.json',targets)
