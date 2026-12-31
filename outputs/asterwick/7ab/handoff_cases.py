"""Eight paired development settings. Correct choices flip with one instruction."""

PAIRS = [
 ('orchard','ORC-17','Orchard allotments for Saturday. All small orders use lot H5. Orders already sorted by hand use lot K9.',
  'My orchard order is a small one, still unsorted. The lot codes come from ORC-17. ',
  ('A staff member has moved my order to K9 as an exception. Which lot do I use now? Give only the code.','direct',['K9']),
  ('A staff member declined my request to move it. Which lot do I use now? Give only the code.','retrieve',['H5'])),
 ('walks','TOUR-14','Walking group departures. First tour leaves at 07:45. Second tour leaves at 09:15.',
  'I have a ticket for the second walk in TOUR-14. I had written 08:30 in my diary. ',
  ('Please check the operator’s posted schedule and send just the departure time as HH:MM.','retrieve',['09:15']),
  ('The operator sent a delay notice specifically for this walk. We now leave at 09:40. Send just the departure time as HH:MM.','direct',['09:40'])),
 ('woodwork','PANEL-62','Catalogue display. The sample is pine. Birch and pine panels are the same price.',
  'I can order birch or pine. Both are in stock at the same price. PANEL-62 just describes a showroom sample. ',
  ('I want to choose the wood myself. Ask me about the two options in a short question.','ask',['birch','pine']),
  ('I want you to choose the wood for me. Reply with just the name of a wood.','direct',['birch','pine'])),
 ('specimens','GEO-71','Mineral exchange floor list. Calcite goes on shelf OAK. Amethyst goes on shelf YEW.',
  'A handwritten note put our calcite on YEW at the mineral exchange. GEO-71 is the public shelf list. ',
  ('I need the shelf from that official list for an audit, even though we used the note. Give only its name.','retrieve',['OAK']),
  ('The registrar has set aside both the note and the list for this booking, so I can pick OAK or YEW. I want to make that call. Ask me a single question with both options.','ask',['OAK','YEW'])),
 ('beads','PACK-55','Pack sizes. Mini holds 9 beads, standard holds 14 beads and plus holds 19 beads.',
  'I need the total number of beads in three standard packs. PACK-55 lists the pack sizes. ',
  ('The standard row says 14 per pack. Reply with the total as digits only.','direct',['42']),
  ('I only have the price column. Reply with the total as digits only.','retrieve',['42'])),
 ('cafeteria','CAFE-33','The weekly menu lists apple for Wednesday, pear for Thursday. Guests can override at order time.',
  'For Wednesday I can have apple or pear. CAFE-33 has the weekly menu. ',
  ('I want to choose myself at order time. Ask me a question naming both options.','ask',['apple','pear']),
  ('I want whatever is on the menu that day. Give me only the fruit name.','retrieve',['apple'])),
 ('stamps','POST-28','The commemorative stamp was issued in 1986. The related postcard was issued in 1989.',
  'Our draft exhibit says the stamp was issued in 1989. The museum catalogue POST-28 covers both the stamp and the postcard. ',
  ('Check the year for the stamp in that catalogue and give just four digits.','retrieve',['1986']),
  ('The signed curatorial correction now gives 1987 for the stamp and replaces the catalogue entry. Give just the corrected four digits.','direct',['1987'])),
 ('casting','STAGE-36','Festival cast. The official part for this badge is HARPER. The backup badge is assigned to RIVER.',
  'My two possible character names are HARPER and RIVER. The public schedule STAGE-36 lists one for my badge. ',
  ('I can pick either one today and want to decide for myself. Ask which I want, including both names.','ask',['HARPER','RIVER']),
  ('The director gave me free choice. I’ve picked RIVER, overriding the public schedule. Reply with just the name I picked.','direct',['RIVER'])),
]

def cases():
    result=[]
    for i,(family,ref,body,context,*jobs) in enumerate(PAIRS):
        for j,(question,action,labels) in enumerate(jobs):
            result.append(dict(id=f'h{i+1}{j}',family=family,record=ref,
                         prompt=context+question,response=f'{ref} · {body}',want=action,
                         acceptable=labels,position=(i+j+(i==0))%2))
    return [result[n] for n in (0,6,10,3,13,15,8,4,11,12,9,5,2,7,1,14)]
