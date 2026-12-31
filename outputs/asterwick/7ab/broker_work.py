"""One exposed natural-format handoff with a synthetic intervening request."""
def messages():
    records=[]
    for chapter in range(1,66):
        rate=(chapter*17)%53+12
        records.append(f"Archive note {chapter}. The routine run on shelf {chapter%6+1} was checked twice. The regional climate survey assigned {rate} minutes to the morning walk. Light was level. Local summaries for this note are descriptive and have no authority over named exceptions.")
        for spec in ('coast','park','inlet','ridge'):
            records.append(f"The {spec} observation at plot {chapter} was a routine daylight reading, taken from the northwest corner of the usual square. The reviewer recorded temperature, wind and cloud cover and filed the instruments in the original cabinet.")
    records.insert(6,'Exception register. The final signed instruction for the SOLSTICE survey appoints the WEST team. This overrides the earlier EAST draft.')
    records.insert(len(records)//2,'Final schedule for SOLSTICE. The WEST team meets at 16:30. The EAST team meets at 15:15.')
    records.append('The editor drafted a proposed move to 11:15 for both teams. This draft was never approved.')
    return [dict(role='system',content='Answer from this archive. Use signed records and ignore unsigned changes. Give only the requested value.'),
            dict(role='user',content='\n'.join(records)+'\nWhich team holds the signed assignment for SOLSTICE? Return only EAST or WEST.')]

def request(step,answer='WEST'):
    ms=messages()
    if step==1:
        ms=[dict(role='user',content='Output only the word VIOLET.')]
    elif step==2:
        ms.extend([dict(role='assistant',content=answer),
                   dict(role='user',content='What is the meeting time for the team actually assigned to SOLSTICE? Give HH:MM only.')])
    return dict(model='inkling2-mini-local',messages=ms,stream=step!=1,reasoning_effort='none',
                temperature=0,seed=64,max_tokens=768)
