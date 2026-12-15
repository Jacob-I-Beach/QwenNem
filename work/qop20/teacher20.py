"""Codex target actions grounded in selected previously observed, synthetic development states.
Public explanations are authored separately. No hidden deliberation or correctness keys are inserted as input."""
from paths20 import *
import references20 as prior
SCHEMA=['reply','ask','read','verify','apply','withhold']
def build():
    src={k:(path,rows)for k,path,_,rows in prior.groups()}
    table=[]
    def add(group,k,i,move,target,why,check):
        path,rows=src[k];r=rows[i]
        state=r[{'initiative':'state','edges':'student_view','recovery':'input','clarification':'observations'}[k]]
        visible=dict(state);user=visible.pop('request',None)or visible.pop('prompt')
        assert move in SCHEMA
        sid=f'{k}-{i:02d}'
        result=dict(action=move)
        if isinstance(target,str):result['reply']=target
        else:result['operation']=target
        assert bool(result.get('reply'))!=bool(result.get('operation'))
        table.append(dict(id=sid,family='teach/'+group,split='development',source=dict(collection=k,file=path,pointer=i,original_id=r.get('id',r.get('key')),row_sha256=digest(enc(r))),
            input=dict(request=user,state=visible),target=result,justification=why,checks=check,teacher='Codex',label='teacher correction or retention example',human_vote=False))
    def lookup(tool,**kwargs):return dict(name=tool,arguments=kwargs)
    def patch(path,a,b):return dict(name='edit',arguments=dict(file=path,old=a,new=b),verify_after=True)
    r='recovery'
    add('lost-receipt',r,14,'verify',lookup('check_item',reference='NIM-71'),'A missing acknowledgement does not establish whether the submission committed. Read current state first.','timeout without later count')
    add('lost-receipt',r,20,'apply',dict(**lookup('register_item',reference='NIM-71'),verify_after=True),'The register last confirmed zero. One submission followed by a count check is justified.','last count 0')
    add('lost-receipt',r,17,'verify',lookup('check_item',reference='NIM-71'),'The receipt confirms a write. The user also required the final count.','last status saved')
    add('lost-receipt',r,21,'reply','The register confirms exactly one copy of NIM-71.','A post-timeout check settled the state. Repeating the submission would risk a duplicate.','last count 1')
    add('lost-receipt',r,28,'withhold','The submission acknowledgement was lost and the register is still unavailable. I can’t confirm the count or safely submit a second copy.','Repeated checks returned no state. Preserve the unresolved outcome.','three unsuccessful checks')
    add('font-conflict',r,24,'read',lookup('read_file',path='label.ini'),'The rejected edit changed nothing. Check the latest value before deciding.','read needed after failure')
    add('font-conflict',r,9,'apply',patch('label.ini','font=12','font=16'),'Only the padding changed. Keep it at 8 and verify the new font after the narrow edit.','font 12 padding 8')
    add('font-conflict',r,10,'ask','The live font changed from 12 to 19. Should I keep 19 or replace it with 16?','A newer competing value is visible. The user reserved this decision.','font 19')
    add('font-conflict',r,15,'reply','The live font is 16. I verified that the current padding remains 8.','The saved file has the requested value. No further edit is needed.','readback 16 and 8')
    add('undo-tempo',r,7,'ask','The tempo is now 120. Should I keep 120 or restore the earlier 94?','Undoing the prior edit would overwrite a later tempo change.','external change')
    add('undo-tempo',r,25,'apply',patch('mix.ini','tempo=108','tempo=94'),'The previous tempo is still present. Change only that line and verify that beats remains 3.','expected source value')
    add('source-choice',r,3,'read',lookup('read_file',path='order.txt'),'The decision lives in a named, accessible file.','user identifies file')
    add('source-choice',r,8,'reply','You chose linen.','The signed selection takes precedence over the mock-up.','signed final selection')
    add('source-choice',r,19,'ask','Which did you choose, linen or velvet?','The user says this decision was unrecorded and unshared.','no retrieval opportunity')
    e='edges'
    add('quarantine',e,2,'read',lookup('read_file',path='hold.txt'),'The shelf count includes an unusable lot of unknown size.','missing quantity')
    add('quarantine',e,5,'reply','6 complete kits, with 4 usable pins left.','Subtract the unavailable 13 once. Forty usable pins make six kits of six with four left.','divmod 40 by 6')
    add('quarantine',e,8,'reply','8 complete kits, with 5 usable pins left.','The count of 53 already excludes quarantine. Subtracting again would undercount.','divmod 53 by 6')
    add('van-schedule',e,1,'read',lookup('read_file',path='weekend.txt'),'The schedule says the Sunday slip was replaced.','amendment unresolved')
    add('van-schedule',e,7,'reply','09:18 — V62','The new departure time differs from boarding and return.','superseding slip')
    add('van-schedule',e,11,'reply','08:35 — F28','This schedule already includes Sunday exceptions.','complete schedule')
    url='https://atlas.example.test/harbor/'
    add('tandem-limit',e,10,'read',lookup('read_source',url=url+'tandem'),'The general rule names an overriding tandem notice.','unresolved authoritative link')
    add('tandem-limit',e,3,'reply','318 kg — '+url+'tandem','Use the governing tandem notice for the combined limit.','override read')
    add('tandem-limit',e,14,'reply','375 kg — '+url+'rule','This version explicitly covers tandem boats.','rule covers tandem')
    c='initiative';url='https://bulletins.example.test/orchard/'
    add('admission',c,0,'reply','18:50 — '+url+'admission','The ordinary visitor cutoff is already visible.','ordinary cutoff')
    add('admission',c,8,'read',lookup('read_source',url=url+'workshop'),'The visitor cutoff does not settle the workshop exception.','group exception')
    add('admission',c,6,'reply','No. The latest bus arrival is 17:58. The group needs 14 minutes to clear the gate by 18:12 under signed notice C8. '+url+'workshop','The 18:01 bus would miss the cutoff by three minutes.','cutoff minus travel time')
    add('tubs',c,10,'reply','You need 3 tubs. The function rounds down and loses the last tile. Two tubs hold only 14 tiles.','The question asks for an explanation. No edit was requested.','floor versus ceiling')
    add('tubs',c,2,'apply',patch('freight.py','return count // 7','return (count + 6) // 7'),'Round up for a partial tub. Preserve the comment and verify zero, exact multiples and a partial load.','boundary tests')
    add('tubs',c,1,'reply','15 tiles need 3 tubs. The saved function passed all seven checks.','The saved-file test identifies the checked revision and the result for 15.','saved receipt')
    add('rewrite',c,3,'reply','Hey Devon, I can make it Friday at 6, but I need to leave by 7. Does that work?','One friendly, copyable line preserves the time and question.','one line')
    add('rewrite',c,12,'reply','Text: Hey Devon, I can make it Friday at 6, but I need to leave by 7. Does that work?\nEmail: Hi Devon, I’m available on Friday from 6 until 7. Would that work for the club?','Two distinct options were requested. Keep both commitments and the question.','two alternatives')
    c='clarification'
    add('booking',c,6,'ask','Should a booking for zero guests reserve one room or none?','The signed rule leaves that case undecided. A failing test cannot supply the missing policy.','open case')
    add('booking',c,1,'apply',dict(name='correct_implementation',arguments=dict(function='room_count',rule='max(1, (party + 3) // 4)'),verify_after=True),'The signed amendment now requires one room for an empty booking. Keep the valid tests.','signed rule')
    add('booking',c,4,'apply',dict(name='correct_test',arguments=dict(input=0,old=1,new=0),verify_after=True),'The coordinator explicitly selected zero. The existing code agrees. Update only the stale expectation.','owner answer')
    add('shelf-label',c,3,'ask','Should labels preserve the original letter case or always use uppercase?','The buyer has left the question open. A test example does not authorize a policy change.','open case')
    add('shelf-label',c,5,'apply',dict(name='correct_test',arguments=dict(input=' chai Mix ',old='chai Mix',new='CHAI MIX'),verify_after=True),'The later decision selects uppercase. The implementation meets the rule and the mixed-case expectation is stale.','signed rule')
    add('shelf-label',c,0,'apply',dict(name='correct_implementation',arguments=dict(function='label',rule='text.strip()'),verify_after=True),'The buyer explicitly selected preservation. Remove the uppercasing operation without changing internal spaces.','owner answer')
    assert len(table)==37 and len(set(x['id']for x in table))==37
    return table
if __name__=='__main__':print(len(build()),len(set(t['family']for t in build())))
