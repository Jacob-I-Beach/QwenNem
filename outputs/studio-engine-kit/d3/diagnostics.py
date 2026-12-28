"""Post hoc tests of narrow causal hypotheses. Never revise the primary score."""
import re, database
def sql_name_check(rows):
    results=[]
    for r in rows:
        if r['domain']!='SQL' or not r['id'].startswith('credits'):continue
        t=database.assess(r['id'],r['answer'])
        revised,n=re.subn(r'(?i)\bfrom\s+members\b','FROM member',r['answer'])
        if n!=1 or t['core']:continue
        z=database.assess(r['id'],revised)
        results.append(dict(arm=r['arm'],key=r['key'],id=r['id'],original_hits=sum(v['ok']for v in t['raw']),
            revised_hits=sum(v['ok'] for v in z['raw']),isolated=bool(z['core']),replacements=n))
    return dict(rule='After grading the original and D2, change one FROM members to FROM member if present on a failing credits task. Re-run the same six fixtures, keeping original grades untouched.',results=results)
def channel_check(rows):
    items=[]
    for r in rows:
        text=r['answer']
        signs=dict(tool_text='<tool_call>' in text,repeat=bool(re.search(r'(.{8,160}?)\s*(?:\1\s*){3}',text,re.S)),
                   length=r['usage'][-1]['finish']=='length',empty=not text)
        if any(signs.values()):
            items.append(dict(arm=r['arm'],index=r['index'],id=r['id'],key=r['key'],**signs))
    return items
def followup(rows):
    return dict(sql=sql_name_check(rows),signals=channel_check(rows))
