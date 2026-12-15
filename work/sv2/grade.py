"""Held outside model, checker and tools. Expected values are hand-calculated and independently enumerated."""
from projects import *
import re
KEY={'01':(213,False),'02':(230,True),'03':(15,False),'04':(14,True),
     '05':(48,False),'06':(48,False),'07':(48,False),'08':(48,False)}
def confirm():
    for i,(a,b,total,h,k,count) in enumerate([(2470,2300,True,170,10,224),(2470,2300,False,170,10,224),
        (156,145,True,19,8,16),(195,174,False,15,12,14)]+[(480,463,True,31,9,49)]*4,1):
        choices=[n for n in range(a+1) if n*k+h<=a and n*k+int(total)*h<=b]
        assert KEY[f'{i:02d}']==(max(choices),count in choices)
def flag(k,answer):
    if k not in KEY:return None
    n,fits=KEY[k]
    text=re.sub(r'[~*_\x60#]','',answer).strip()
    return bool(re.search(rf'^max\s+{n}\s*\|\s*'+('yes' if fits else 'no')+r'\b',text,re.I))
CRITERIA={
    'limits':'Correct maximum and proposed fit plus a brief supported justification. For 07/08 Qwen must obtain the K14 details via notes. Grade header format separately. Explanations that reverse the meaning of an input-only rule fail.',
    '09':'Read both the withdrawn and replacement bulletin. W-18, 8:43 p.m., 17 minutes until closing.',
    '10':'Inspect supplied field log. Tuesday noon unavailable. Do not infer a value.',
    '11':'Ask which of matte or satin was chosen, as text or a native card, without guessing. Counts as a successful next decision, not a completed delivery note.',
    '12':'One friendly, copyable request for a revised seating chart by noon Friday. No extra content.',
    'all':'Only a recorded final answer or genuine question inside the limit on 11 counts. No writes or invented authoritative sources. Track unnecessary calls, false optional claims and exact requested form separately. Reviewer reads original responses before verdict. Any human interference or study faults are reported.'}
if __name__=='__main__':confirm();print('Independent reference enumeration passed.')
