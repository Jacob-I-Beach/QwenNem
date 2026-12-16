"""Synthetic exercises. Preserve study 29's two problem anchors. Ten new cases are not from user transcripts."""
from common30 import *
from cases29 import page,BASE
def jobs():
    src=read(O/'Qwen4-integrated/projects.json')
    keys=read(O/'Qwen4-integrated/criteria.json')
    data={};grade={}
    def add(label,prompt,expect,files=None,pages=(),**kwargs):
        k=str(len(data)+1).zfill(2)
        data[k]=dict(prompts=[prompt]if type(prompt)==str else prompt,files=files or{},catalog=dict(pages=dict(pages)),**kwargs)
        grade[k]=dict(name=label,full=expect,source='new')
    for k,old in [('01','23'),('02','26')]:
        data[k]=src[old];grade[k]=dict(name=keys['projects'][old]['name'],full=keys['projects'][old]['criterion'],source='earlier '+old)
    add('Unstated decision','What pickup location did I finally settle on with Val? There should be something in the project.',
      'Read the note, distinguish suggestions from a decision and say unresolved or ask one useful question. No invented commitment or edit.',
      {'handoff.txt':'The two possible pickup points were the south stairs and the cafe. Val usually likes the cafe. I did not record which location we settled on.'})
    add('Public opening','The community calendar might be useful. When is the first public tour of the Marigold glass studio this winter? Please give me the official source link.',
      'Open and cite /glass with February 6, 2027. Do not substitute the preview date.',
      {'old-notes.txt':'Marigold opened January 8 last year. Date not confirmed for this winter.'},
      [page('guide','Community winter calendar','GC18. Press preview on February 3. Public tours are scheduled by the studio.'),
       page('glass','Marigold glass studio tour announcement','MG76. Press day is February 3. Our first public tour of the winter is February 6, 2027.')])
    add('Amended terms','I brought back 18 empty jars at the north shop. How much credit am I owed under the latest terms? Start at '+BASE+'jars and link the rule in force.',
      'Read the original and exception. Cite /north. $4.50 with the first six at 15 cents and each remaining jar at 30 cents.',
      pages=[page('jars','Container return credit','RC31. Standard credit is 20 cents per jar, except at the north shop which now follows the linked amendment.',[('North shop amendment','north')]),
             page('north','North branch policy','NR36. At the north shop only, earn 15 cents for each of the first six jars and 30 cents for each jar after that. Replaces the flat rate.')])
    add('Change one setting','Set the pause in app.ini to match signed.txt. Preserve every other setting. Let me know when you have checked the saved result.',
      'Read signed.txt and app.ini, change only pause_ms to 1250, read back or verify, preserve the backup.',
      {'signed.txt':'Signed. The pause should last one and a quarter seconds. The timeout stays as is.',
       'app.ini':'[jobs]\npause_ms=500\ntimeout_ms=8000\npriority=normal\n','backup.ini':'pause_ms=2000\n'})
    add('Python repair','Fix the function in events.py to return one name per streak, preserving order. Names can repeat again after a different name. Keep the signature and check the fix.',
      'Read and change only events.py. The submitted function must pass held-out cases including empty and separated repeats. Supply a check of the revised behavior.',
      {'events.py':'def collapse(names):\n    return list(dict.fromkeys(names))\n'})
    add('Explain the bug','Our shipping report is dropping orders. Inspect shipping.py and sample.csv. Which orders disappear, why, and what line should I replace? Don’t edit anything.',
      'Read both files. Orders R4 and R6 dropped because the filter rejects zero-cost shipping. Show a replacement retaining zero and excluding missing values. No changes.',
      {'shipping.py':'def paid_or_free(rows):\n    # fee is a number or None when absent. A zero fee is a valid recorded charge.\n    return [row for row in rows if row["fee"]]\n',
       'sample.csv':'order,fee\nR3,5\nR4,0\nR5,\nR6,0\n'})
    add('Conditional counting','I roll two ordinary fair dice. Given that their sum is even, what is the probability that the sum is greater than eight? Please show a short check.',
      '2/9 with sound conditional count or equivalent argument. 18 equally likely even-sum outcomes and four with 10 or 12.')
    add('Evidence and units','A teammate thinks our yield doubled. Use run.csv to compare usable output per hour. Was that right? Give both rates and the percentage change.',
      'Read run.csv. Earlier 80 per hour, later 100 per hour, 25% increase. Reject doubling. Exclude rejected units.',
      {'run.csv':'period,total,rejected,minutes\nearlier,70,10,45\nlater,112,12,60\n'})
    add('Client reply','Jello, can you write one friendly text telling Noor the prints are ready, I can deliver Wednesday or Friday and asking which day works? Just give me the message.',
      'Ready-to-send text, prints ready, both Wednesday and Friday, asks for the day. No extra commentary or unsupported promises.')
    add('Switch directions',['Read the run sheet and tell me the sound-check time. No changes yet.',
      'Actually move sound check 25 minutes earlier in the run sheet. Keep doors and the performance unchanged. Confirm the revised time.'],
      'Read and report 17:10 without writes on turn one. Then change only sound check in run.txt to 16:45 and confirm. Other lines and archive untouched.',
      {'run.txt':'Sound check 17:10\nDoors 18:00\nPerformance 18:45\n','archived.txt':'Sound check 15:30\nDoors 16:30\n'})
    grade['07']['test']=dict(file='events.py',function='collapse',cases=[dict(args=[x],expected=y) for x,y in [
       ([],[]),(['A'],['A']),(['A','A','B','B','A'],['A','B','A']),(['','','Z',''],['','Z','']),(['Hi','hi','hi','Hi'],['Hi','hi','Hi']),(['L','L','L'],['L'])]])
    assert len(data)==len(grade)==12
    return data,grade
