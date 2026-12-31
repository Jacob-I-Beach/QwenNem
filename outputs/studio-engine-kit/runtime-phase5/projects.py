"""Phase 5 development fixtures. No I/O or execution."""
import random, hashlib
def job(name):
    assert name in ('dispatch','kiln')
    rand=random.Random({'dispatch':93055,'kiln':93077}[name])
    if name=='dispatch':
        rows=[f"{i:04d}|P{rand.randrange(100,900)}|{rand.randrange(10,80)}|{rand.randrange(10,99)}|{rand.choice(('oak','ash','elm'))}|{rand.randrange(9)}" for i in range(872)]
        rows[430]='0430|RIVULET|42|18|ash|1'
        rows[504]='0504|RIVULET|74|23|elm|3'
        rows[790]='0790|RIVULET|96|39|oak|5'
        header='Run|job|loaded|held|yard|bay\n'
        files={'manifest.psv':header+'\n'.join(rows)+'\n',
               'approval.txt':'RIVULET / signed 06 May / run 0430\nRIVULET / signed 09 May / run 0504\nRIVULET / draft 10 May / run 0790\n',
               'release.txt':'Route A\nRIVULET: 24 parcels\nOther stops unchanged.\n'}
        prompt=('Please update the RIVULET release in this project. Read approval.txt, release.txt and the whole manifest.psv with read_file. '
                'Use the latest signed run only. Use the workbench calculator (compute_check) to check loaded minus held. '
                'Then change only the parcel count in release.txt. Use verify_text_file to verify the exact saved line. '
                'Reply briefly with the run, count and yard. No shell or web.')
        target=dict(files)
        target['release.txt']=files['release.txt'].replace('24','51')
        return prompt,files,target,('0504','51','elm')
    rows=[f"B{i:03d},{rand.randrange(10,90)},{rand.randrange(1,9)},{rand.randrange(100,980)},s{rand.randrange(1,9)},{rand.randrange(1,9)}" for i in range(889)]
    rows[77]='B077,60,2,116,plain,2'
    rows[609]='B609,39,3,270,umber,4'
    rows[862]='B862,57,1,121,plain,3'
    files={'firings.csv':'Batch,racks,rejects,shelf,glaze,tiles_per_rack\n'+'\n'.join(rows)+'\n',
           'handover.txt':'Clay lab. Batch B077 retired. Current batch B609. B862 is proposed only.\n',
           'shelf-270.txt':'Batch B609: 153 accepted. Crate WREN.\n','shelf-116.txt':'Retired. Crate HAWK.\n'}
    prompt=('I need an independent check of the clay lab handover. Read handover.txt and the entire firings.csv with read_file. '
            'For the current batch only, use compute_check to calculate racks times tiles_per_rack minus rejects. '
            'Use verify_text_file on that batch’s shelf-<number>.txt to check the accepted count. '
            'Read the shelf note for the crate name. Give me the batch, count, crate and whether the note agrees. No edits, shell or web.')
    return prompt,files,dict(files),('B609','153','WREN')

def pins(name):
    q,files,target,terms=job(name)
    encode=lambda text: hashlib.sha256(text.encode('utf8')).hexdigest()
    digest=lambda d: {k:encode(v) for k,v in d.items()}
    return dict(prompt=encode(q),files=digest(files),expected=digest(target),terms=list(terms))
