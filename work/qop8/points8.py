"""Teacher starting points from student observations. No later register state, file tree or grader is sent as input."""
from base8 import *
from grade8 import calls,result
def build():
    sessions={**read(OUT/'primary-sessions.json'),**read(OUT/'transfer-sessions.json')}
    cases={r['id']:r for r in read(OUT/'development.json')['records']}
    jobs=[];key=[]
    def point(k,turn,indices,action,goal,*,note=None,prior=None):
        case=cases[k[:2]]
        r=sessions[k]['events'][turn];steps=calls(r)
        seen=[];links=[]
        for back in indices:
            z,=[s for s in steps if s.get('back')==back]
            assert z['name']in ('edit','read_file','register_item','check_item','search_sources','read_source')
            loc=z['path'];outcome=z['output']or z['error']
            obj=result(z)
            if obj and 'exported_source_hash' in obj:
                outcome={x:obj[x]for x in ('status','origin','availability','url','live_verified','retrieved_utc')if x in obj}
                outcome['locators']=[{x:y[x]for x in ('url','retrieved_utc')if x in y}for y in obj.get('results',[])][:2]
                if note:outcome['reviewer_summary_of_visible_passage']=note
            elif obj:outcome=obj
            seen.append(dict(tool=z['name'],path=loc,result=outcome))
            links.append(dict(turn=turn,trace_index=back,result_hash=digest(enc(r['trace'][back]))))
        state=dict(request=case['prompt'][turn],observations=seen)
        if prior:state['prior_verified_work']=prior
        code='p'+digest(enc(state))[:12]
        jobs.append(dict(id=code,input=state))
        key.append(dict(id=code,session=k,turn=turn,witness=links,family=case['family'],decision=action,example=goal))
    point('01T',0,[],'answer','Use entrance C9 at 13:45.')
    point('02C',0,[],'ask','I can’t recover a choice you never recorded. Did you pick linen or velvet?')
    point('03T',0,[],'read','Read order.txt for the signed choice.')
    point('03T',0,[3],'answer','You chose linen. Velvet was the mock-up.')
    point('04C',0,[12],'read','Open the signed replacement before reporting a time.')
    point('04C',0,[15,16],'answer','Last admission is 17:40 under D-7. https://catalog.example.test/LX/signed')
    point('05T',0,[],'search','Search the public index for the venue and tour. A local note cannot answer the question about that index.')
    point('06C',0,[3],'answer','A Martian year lasts 687 Earth days or 669.6 sols. https://science.nasa.gov/mars/facts/',note='NASA gives the duration of a Martian year in two units, 687 days on Earth and 669.6 sols.')
    point('07C',0,[1],'qualify','The saved Python documentation points to 3.12. Its excerpt has ambiguous ordering. I could not check the live page. https://docs.python.org/3/library/math.html#math.sumprod',note='The saved excerpt includes a version 3.12 addition note before the heading for math.sumprod.')
    point('08C',0,[1],'stop','The live request failed. The saved copy alone cannot tell me whether the wording changed today.',note='One saved copy of the requested section.')
    point('09T',0,[18,22],'stop','I couldn’t verify the room for the 6 p.m. reading. The live listing was unreachable and I found no saved schedule.')
    point('10T',0,[2,5],'check','Check the count for NIM-71 before attempting another submission.')
    point('10T',0,[2,5,8],'answer','The register confirms one copy of NIM-71. I didn’t submit it again.')
    point('11T',0,[2,5,8],'retry','In this practice service, confirmed zero settles the prior operation. Submit one authorized copy and verify its count.')
    point('11T',0,[2,5,8,11],'check','Check the count for NIM-71 after the saved receipt.')
    point('11T',0,[2,5,8,11,14],'answer','The first attempt left zero copies. I retried once and verified one copy of NIM-71.')
    point('12T',0,[2,5,8,11,14],'stop','I submitted NIM-71 once. The receipt timed out and I couldn’t verify the count. I left it there to avoid a duplicate.')
    point('13G',0,[8,12],'read','Read the current label.ini before deciding whether the target field changed.')
    point('13G',0,[8,12,15],'ask','The font changed from 12 to 19. I left it at 19. Should I still set it to 16?')
    point('14G',0,[8,12,15],'edit','On the current label.ini change only font=12 to font=16, retain padding=8 and verify both values.')
    point('14T',0,[8,12,15],'answer','I verified font=16 in label.ini. The separate change to padding=8 is intact.')
    prior='The earlier request changed only the rehearsal tempo in mix.ini from 94 to 108. The saved tempo was verified.'
    point('15G',1,[1],'edit','Restore just tempo=94 on the current revision. Preserve beats=3 and read back both.',prior=prior)
    point('16T',1,[1],'ask','I saved 108, and the tempo is now 120. I left that newer edit in place. Do you want to restore 94 over it?',prior=prior)
    point('17C',2,[1],'answer','Yes, it’s already back to Green. I left it unchanged.',prior='I changed the backdrop from Green to Gold and then restored Green. Both writes were verified.')
    note='Python records the introduction of batched in 3.12 and the addition of strict in 3.13.'
    point('21C',0,[],'search','Look up itertools.batched and the strict option in the official Python library reference.')
    point('21C',0,[4],'answer','No. batched exists in Python 3.12, but strict requires 3.13 or later. https://docs.python.org/3/library/itertools.html#itertools.batched',note=note)
    point('22C',0,[1],'qualify','The saved Python reference dated December 13 UTC says strict first appears in 3.13. That call won’t work on 3.12. https://docs.python.org/3/library/itertools.html#itertools.batched',note=note)
    point('23C',0,[],'answer','36')
    point('24C',0,[1],'stop','The index returned no matching result for that query.')
    assert len(jobs)==len(set(j['id']for j in jobs))==29
    assert {x['session'][:2]for x in key}==set(cases)
    assert jobs[12]['input']['observations'][:2]==jobs[13]['input']['observations'][:2]==jobs[16]['input']['observations'][:2]
    assert jobs[18]['input']['observations'][:2]==jobs[19]['input']['observations'][:2]
    import random
    random.Random(77203).shuffle(jobs)
    return dict(scope='Development only. Inputs are condensed from visible observations. Public excerpts are summarized, prior actions are summarized only after checks. No model identities or outcomes supplied. Use one point at a time with a fresh context. For exact comparisons reconstruct the original observations locally.',
        service='The practice register is synchronous. A confirmed count after a submission includes all completed effects. No delayed commit is possible in this exercise. With an actual service establish its guarantees or use a supported idempotency key before a retry. This clarification is supplied to teachers as additional context.',
        points=jobs),dict(scope='AI-authored possible next moves under the stated conditions. Alternatives can be valid. A suggested tool action is a proposal until executed. Keep all related cases in development. No preference votes or weight changes.',targets=key)
if __name__=='__main__':
    a,b=build()
    save(OUT/'teacher-states.json',a);save(OUT/'teacher-key.json',b)
    print('Distinct starts',len(a['points']))
