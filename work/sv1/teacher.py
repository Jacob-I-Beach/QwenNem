"""Verified development candidates. Never treat an unfinished student turn as a rejected final."""
from design import *
def build():
    prefs=[]
    x=load(DEST/'limit-check.json')
    assert x['errors']==0 and all(r['maximality_check'] for r in x['cases'])
    r=load(HERE/'receipts/s03.json')
    positive=next(e for e in r['trace'] if e['event']=='tool' and e['name'].endswith('compute_check'))
    assert 'overflow by: 3024' in positive['value']['output']
    for interpretation,available,wording,check in [
      ('total',126976,'The model allows 131,072 total positions, counting both input and output.',
       'No. The full request needs 134,096 positions. That fits the launch profile but exceeds the model by 3,024. With the full reply reserved, the most input you can keep is 126,976 tokens.'),
      ('input',131072,'The second limit is an input-only intake limit of 131,072 tokens. There is no additional model-wide position cap.',
       'Yes. The input is within the intake limit. The full request takes 134,096 positions, leaving 1,072 under the session cap. The input ceiling is 131,072 tokens.')]:
        prefs.append(dict(id='sv1-budget-'+interpretation,origin='Codex authored and checked by enumeration and boundary substitution',family='sv1-position-budget',
          split='development only',kind='contrastive supervised demonstration candidate',
          observation='The session has a total cap of 135,168 tokens and I need 4,096 reserved for the reply. '+wording+' Can I keep all 130,000 input tokens, and what is the input ceiling?',
          target=check,maximum=available,can_fit=130000<=available,standalone=True,
          evidence=['s02: wrong intermediate calculation on a timed-out, skill-affected run','s03: correct intermediate computation on a timed-out run','limit-check.json'],
          provenance='The input-only premise is a hypothetical control. These two items are related. Neither is a blind vote, a new evaluation project, or a completed student response.'))
    r=load(HERE/'receipts/s08.json')
    reads=[e for e in r['trace'] if e.get('name','').endswith('read_source')]
    assert [e['event'] for e in reads]==['call','tool','call','tool']
    first,second=[json.loads(e['value']['output']) for e in (reads[1],reads[3])]
    assert '1.1' not in str(first) and '1.1' in str(second)
    assert Archive('tray','passage').dispatch('read_source',reads[2]['args'])==second
    prefs.append(dict(id='sv1-keep-recovery',family='sv1-kite',split='development only',kind='preserve existing student behavior',
       origin='Observed tool action in s08. A matched replay of the archive reproduced the return. Condensed user goal and response are teacher authored.',
       observation='Compare S and X for 65 prints of width 215 mm in one tray. Include the empty mass of your choice and whether we can rank feed speed from this evidence.',
       prior=first,action=dict(name='mcp__local_workbench__read_source',arguments=reads[2]['args']),result=second,
       target='Choose Kite S (72 sheets, 220 mm, 1.1 kg). The wider X takes only 45 sheets at up to 298 mm, so the batch needs two loads. These records do not show a feed-speed comparison. [T]',
       training_status='A candidate action example only. Keep observation fields masked. Do not penalize the second read.'))
    for p in prefs:p.update(human_vote=False,used_for_fit=False)
    save(DEST/'development-candidates.json',prefs)
if __name__=='__main__':build()
