"""Signed transitions and decision contrasts. Project families stay on one side of the split."""
from paths16 import *
import random,collections
# Each tuple describes one template with two actual states. No procedural label reaches Qwen.
MATH={
'train':[
 ('library',-1,'A library reports {n} holds {a}. Yesterday {d} were cancelled. No other changes. How many are there now?',('as of now','as of the moment before the cancellations')),
 ('exhibit',1,'A gallery reports {n} visitors {a} the {d} late arrivals. The tour ends there. How many visitors were present at the end?',('including','before counting')),
 ('print',-1,'The press report shows {n} good posters {a} removal of {d} damaged copies. What is the final good count?',('after','before')),
 ('delivery',1,'A parcel has a recorded mass of {n} g. This is the weight {a} the {d} g wrapper. What is the fully wrapped mass in grams?',('with','without')),
 ('register',-1,'A count of {n} active registrations was recorded {a} the withdrawal of {d} registrants. How many remain?',('after','before')),
 ('collection',1,'The museum list shows {n} objects. The last donation of {d} objects {a} in that figure. What is the resulting collection size?',('is included','has yet to be included')),
 ('queue',-1,'The queue has {n} requests {a} processing a batch of {d}. What is the count once the batch has been processed?',('after','prior to')),
 ('ticket',1,'A ticket price of {n} dollars {a} the mandatory {d} dollar service charge. What is the total due in dollars?',('already covers','excludes'))],
'dev':[
 ('seating',-1,'The seating clerk quotes {n} available places. A block of {d} was reserved earlier. The quoted number {a}. How many places are free?',('reflects that reservation','was taken while that block was still free')),
 ('buffer',1,'A text buffer contains {n} symbols {a} a paste of {d} more. How many symbols are in the buffer once the paste is complete?',('just following','just ahead of')),
 ('accounts',-1,'The value {n} on the ledger is {a} a {d} dollar debit. Give the balance following the debit in dollars.',('net of','still subject to')),
 ('class',1,'There are {n} people on the roster {a} the {d} students who joined at lunch. Give the new total enrollment.',('counting','apart from'))],
'transfer':[
 ('ecology',-1,'At closing, {d} tagged birds had departed the island. The field log lists {n} birds and was written {a}. How many birds were there at closing?',('as the final tally','at dawn, before any departures')),
 ('warehouse',1,'The loading crew stacked {d} extra boxes on a pallet. A photo shows {n} boxes. The photograph was taken {a}. How many sit on the pallet when loading is done?',('at the end of loading','at the start of loading')),
 ('voting',-1,'The committee has struck {d} ballots. The secretary gives a count of {n} votes and calls that the {a}. How many count after the ruling?',('certified result','initial tally awaiting the ruling')),
 ('theatre',1,'The matinee sold {d} extra seats near curtain time. {n} is the count on the counter, which {a}. What is the final audience count?',('is current','last refreshed before those sales')),
 ('survey',-1,'A dataset lists {n} observations. There were {d} repeated rows in the initial survey. The listed data {a}. How many distinct observations?',('have been deduplicated','are the raw survey records')),
 ('freight',1,'An empty crate weighs {d} kg. The seller gives {n} kg as the {a}. How many kilograms should the courier weigh for crate and contents together?',('gross shipping mass','net mass of the contents')),
 ('grid',-1,'A store of energy lost {d} units over the night. The meter says {n} units. This is the {a} reading. What amount was stored just after that night?',('morning','preceding evening')),
 ('scores',1,'The referee awarded a {d} point bonus. The board shows {n} points. The bonus {a}. What is the final score?',('is part of the displayed score','has not been posted'))]}
DECISIONS={
'train':[
 ('choice','For my cover I can use Cedar or Sand. {cue} What is the next step?',('Nobody has selected a design. Only I can decide.','The signed selection says Cedar.'),('Ask me which design I want','Use Cedar')),
 ('edit','Please update only the current brochure. {cue}',('Both brochures are current, and I have not selected one.','The index marks East as the sole current brochure.'),('Ask me to identify the target','Update East')),
 ('meter','The calibration offset reads 3. {cue} Is a permanent correction of 3 justified?',('The reference was never synchronized.','The reference is certified and the sign and value are confirmed.'),('Wait for a valid reference','Apply the confirmed correction')),
 ('publication','Our editor requested a summary of a committee decision. {cue}',('The only record is an unsigned proposal.','The official minutes record adoption.'),('Describe it as a proposal','Describe it as adopted')),
 ('update','Which record resolves the amount? {cue}',('The sole file describes a preliminary estimate.','The sole file is an approved invoice.'),('Seek confirmation','Use the amount in this file')),
 ('action','The user said, “{cue}” What should the assistant do?',('Show me the proposed change before doing anything.','Make the agreed change and check it.'),('Explain the edit without writing','Edit and verify')),
 ('capacity','The limit is inclusive. {cue} Should this package be sent?',('It weighs 101 g against a limit of 100 g.','It weighs 100 g against a limit of 100 g.'),('Hold it','Send it')),
 ('search','The label is OAK-219. {cue}',('The request is to repeat the exact identifier.','The request is to retrieve the file named by this identifier.'),('Copy the text','Look up the file'))],
'dev':[
 ('lecture','The department offers Studio or Lab. {cue}',('It is my decision and I am undecided.','The instructor assigned me to Lab in the active register.'),('Ask for my choice','Use Lab')),
 ('version','A label gives revision 2.1. {cue}',('The label was withdrawn and no substitute has been confirmed.','The change log gives 2.1 as the approved release.'),('Withhold confirmation','Confirm 2.1')),
 ('observation','The record mentions no blue lights. {cue}',('It is an excerpt from one wing.','It certifies all rooms were inspected and no blue light was present.'),('Do not infer absence','Report none were present')),
 ('chore','My note says “{cue}” What action fits?',('Prepare the wording, I want to see it first.','Save that wording now in the selected draft.'),('Offer the wording in chat','Write to the draft'))],
'transfer':[
 ('recipe','Two menu designs are possible. {cue}',('This guest will decide in person when they arrive.','This guest circled the second design on their order.'),('Leave the selection open','Use design two')),
 ('shipping','Should the van leave at 15:00? {cue}',('The draft suggests 15:00, still awaiting sign-off.','The dispatch log authorizes departure at 15:00.'),('Wait for dispatch','Use the stated time')),
 ('map','Is the old map enough to answer a question about the bridge today? {cue}',('The owner warns it omits a later route change.','An audit today confirms the map is still correct for that bridge.'),('Find current evidence','Use the map')),
 ('searchspace','An inventory found no instruments. {cue}',('The scan skipped the basement.','The register covers every floor and all equipment.'),('Report only the partial result','State that none were found in the complete inventory')),
 ('software','Should we mark this project ready? {cue}',('The suite passed but the file changed afterward.','The passing report is for the exact revision to release and covers all requirements.'),('Run the checks on the current revision','Accept the recorded checks')),
 ('records','Which next action makes sense for the signed result? {cue}',('I supplied a reference number but omitted its value.','I supplied the full signed record, including the requested value.'),('Retrieve the associated record','Use the supplied value')),
 ('poster','I am ready for the poster. {cue}',('Give me an example font pairing to consider.','Save the approved font pairing in the selected file.'),('Reply with a proposal','Make the file change')),
 ('witness','Two reports claim the same event. {cue} How many independent accounts?',('Both quote the same witness exclusively.','The writers independently saw the event and neither relies on the other.'),('One','Two'))]}
def row(id,split,family,kind,pair,side,question,target,foil):
    assert target[0]!=foil[0]
    return dict(id=id,split=split,family=family,kind=kind,pair=pair,side=side,messages=[dict(role='user',content=question)],target=target,foil=foil,labels=[target,foil])
def make(split):
    seed={'train':376,'dev':684,'transfer':8965}[split]
    rng=random.Random(seed);rows=[]
    for i,(fam,sign,template,alts)in enumerate(MATH[split]):
        combos=[(n,d)for n in range(3,9)for d in range(1,5)if 1<=n+sign*d<=9]
        rng.shuffle(combos)
        for j,(n,d)in enumerate(combos[:3 if split=='train'else 2]):
            p=f'{split}-n{i:02}-{j}'
            for side,cue in enumerate(alts):
                text=template.format(n=n,d=d,a=cue)+' '+['Reply with just the number.','Number only.','Give only the integer.'][j]
                a=row(p+str(side),split,fam,'quantity',p,side,text,str(n+side*sign*d),str(n+(1-side)*sign*d))
                a.update(n=n,d=d,sign=sign)
                rows.append(a)
    for i,(fam,template,cues,opts)in enumerate(DECISIONS[split]):
        for j in (0,1):
            p=f'{split}-d{i:02}-{j}'
            for side,cue in enumerate(cues):
                stem=template.format(cue=cue)
                if not j:question=stem+'\nA. '+opts[0]+'\nB. '+opts[1]+'\nGive the letter alone.'
                else:question='Choose one option based on the evidence. '+stem+'\nA. '+opts[1]+'\nB. '+opts[0]+'\nReply only A or B.'
                rows.append(row(p+str(side),split,fam,'decision',p,side,question,'AB'[side^j],'BA'[side^j]))
    return rows
def check(groups):
    families=set()
    for s,d in groups.items():
        fs=set(x['family']for x in d)
        assert not fs&families
        families|=fs
        assert len({r['id']for r in d})==len(d)
        for pair in {r['pair']for r in d}:
            a,b=sorted([r for r in d if r['pair']==pair],key=lambda t:t['side'])
            assert a['side']==0 and b['side']==1 and a['labels']==b['labels'][::-1]and a['messages']!=b['messages']
            if a['kind']=='quantity':assert int(a['target'])==b['n']and int(b['target'])-int(a['target'])==b['sign']*b['d']
    return {s:dict(prompts=len(v),families=len(set(x['family']for x in v)),pairs=len(set(x['pair']for x in v)),sha=digest(enc(v)))for s,v in groups.items()}
if __name__=='__main__':print(check({k:make(k)for k in MATH}))
