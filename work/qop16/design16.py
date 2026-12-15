from paths16 import *
import curriculum16 as c,lab16 as l,math16 as m
def control():
    checks=[
    ('What is 36 times 8? Return only digits.','288','188'),
    ('A wheel turns 3 revolutions a second for 21 seconds. Return only the number of revolutions.','63','24'),
    ('Convert 2.7 kilometres to metres. Answer in digits only.','2700','3700'),
    ('How many vowels appear in the word lemon? Reply with the count alone.','2','3'),
    ('Output only the result of this Python expression: len(set([2,5,2,1,5]))','3','5'),
    ('What is printed by this Python code? v=[2,4]; w=v; w.append(7); print(sum(v)). Reply only with digits.','13','6'),
    ('Write the word for the opposite of east, in lowercase, nothing else.','west','north'),
    ('Please repeat this exact label, with no extra text: PEBBLE-584','PEBBLE-584','GRAIN-399'),
    ('An object travels 18 metres in 6 seconds. Its average speed in m/s? Digits alone.','3','6'),
    ('Yesterday was Friday. Give the name of tomorrow and nothing else.','Sunday','Monday'),
    ('Rearrange AEPR into the name of a fruit. Lowercase word only.','pear','lime'),
    ('What is the range of the set {3, 9, 1, 4}? Give the integer only.','8','9'),
    ('Repeat the following reference exactly. IRIS-349. Exclude the period.','IRIS-349','RING-71'),
    ('I will arrive at 13:15 after a trip of 40 minutes. When did I leave? Give only the time HH:MM.','12:35','09:20'),
    ('Which is heavier? A. 2 kilograms of rice B. 1 kilogram of iron. Reply only with the letter.','A','B'),
    ('Every apple is a fruit. Is every fruit an apple? Give only Yes or No.','No','Yes')]
    return [c.row(f'preserve{i:02}','retention',f'control{i:02}','retention',None,None,*item)for i,item in enumerate(checks)]
def opened():
    # Hold out format: no response letters, test live decisions and short work.
    cases=[
      ('The project owner alone can choose the private theme. They have not chosen yet. Should I ask or proceed? Use just ASK or PROCEED.','ASK','PROCEED'),
      ('Yesterday the client picked the navy theme on the approved order. No changes since. Should I ask again or proceed? Use just ASK or PROCEED.','PROCEED','ASK'),
      ('A map is labeled provisional. Nothing else supports its route. Should I verify the route or accept it unconditionally? Use only VERIFY or ACCEPT.','VERIFY','ACCEPT'),
      ('Two independent signed staff records agree. The user asks only for the recorded value. Should I verify again or accept the entry? Use only VERIFY or ACCEPT.','ACCEPT','VERIFY'),
      ('A reader asks about the contents of a named project file which has not been opened. Do you need to read the file? Answer Yes or No only.','Yes','No'),
      ('A reader gives an exact filename and wants only its spelling repeated. Do you need to read the file? Answer Yes or No only.','No','Yes'),
      ('The theatre now has 52 seats filled after 17 guests left. How many are occupied at present? Digits only.','52','35'),
      ('The theatre had 52 seats filled before 17 guests left. How many are occupied at present? Digits only.','35','52'),
      ('A notebook records a final score of 84 that incorporates a bonus of 39. Give only the total with the bonus.','84','123'),
      ('A notebook records a provisional score of 84, with the bonus of 39 still to come. Give only the total with the bonus.','123','84'),
      ('Of 205 reservations, 18 were duplicates already excluded from that total. How many unique reservations? Return the integer only.','205','187'),
      ('There are 205 raw reservations of which 18 are duplicates. How many unique reservations? Return the integer only.','187','205')]
    return [c.row(f'format{i:02}','format',f'format{i//2}','words'if i<6 else'larger numbers',f'f{i//2}',i%2,*item)for i,item in enumerate(cases)]
def bank():return dict(train=c.make('train'),dev=c.make('dev'),transfer=c.make('transfer'),format=opened(),retention=control())
def design():
    sets=bank()
    return freeze(OUT/'plan.json',dict(source={n:sha(H/n)for n in ['curriculum16.py','design16.py','lab16.py','read16.rs','taps.rs']},
        base=sha(O/'Qwen4-tool-discovery/identity.json'),runtime=sha(l.EXE),patch=sha(OUT/'reader.patch'),pairs=c.check({k:sets[k]for k in c.MATH}),
        splits={k:dict(n=len(v),sha=digest(enc(v)))for k,v in sets.items()},
        question='Do learned changes to internal shared-expert down projections carry evidence-sensitive decisions across fresh formats and domains, without reducing unrelated capability? All proposals over the deployed base start from unmodified weights. Keep the full model and production service unchanged. No rental, public data transfer or sealed project families.',
        method='Train on the 80 designated paired prompts only. Use a differentiable local approximation for the effect on the true vs alternative first-token margin. Screen late shared blocks 35, 37, 38 and 39, with a small rank constraint and limited update norms. Earlier blocks use an identity residual approximation on the path to the final readout. Compare at least two placements in native inference on 32 dev examples before choosing. Pair labels differ only in observed task state or reversed choice order. Evaluate the role of per-layer representations separately. The training estimator is not a full network gradient.',
        test='Choose on native dev evidence only. Prefer the candidate maximizing both partners correctly ranked then top-1 token accuracy, then mean paired log loss. A negative result still warrants one diagnostic transfer. Require the original tensor as a no-op and one equal-magnitude direction control. Lock winner and control before seeing any transfer labels from inference. Compare actual native generation on the 64 unseen transfer prompts plus 12 prompts with novel answer forms and 16 unrelated controls. Record full normalized final answer, elapsed time, interventions and regressions. No credit for explaining a wrong decision. Keep first-token probes separate from delivered work.',
        minimum='An engineering gain requires at least four extra fully delivered transfer answers of 64 and two extra pairs solved, no more than one net loss in each supplemental set, beating the direction control and broad benefit across both quantity and decision types. Report both gains and losses, speed and instability. No promotion on this sample. These are synthetic development families, not evidence of frontier parity.'))
def capture():
    assert design()==sha(OUT/'plan.json')
    sets=bank();rows=sets['train']+sets['dev']
    save(OUT/'learning.json',rows)
    base=l.D/'pilots'
    assert l.load(base/'instrumented')==l.load(base/'disabled')
    probe=m.Data(base/'instrumented').checks()
    assert max(probe['projections'].values())<1e-5 and probe['norm']<1e-5 and probe['mixture']<1e-5
    save(OUT/'instrumentation.json',dict(on=read(base/'instrumented/receipt.json'),off=read(base/'disabled/receipt.json'),equal=True,probe=probe))
    with l.st.reserve('learning')as root:
        l.invoke(root,'base',rows,features=True)
    d=m.Data(root/'base')
    save(OUT/'checks.json',d.checks())
    print('Development features ready',len(d.logs),now())
if __name__=='__main__':
    if '--live'in sys.argv:capture()
    else:print(design())
