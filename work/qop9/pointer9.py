"""Prototype. An explicit unresolved document reference can make a proposed final-answer call wasteful.
Returning a reference never opens it. The ordinary agent retains all authority over the next action.
"""
import re
REF=re.compile(r'https://[^\s<>)\]]+|(?<![\w/.])[\w./-]+\.(?:txt|csv|md|pdf|json|ini|toml|html|docx)\b',re.I)
DEP=re.compile(r'\b(?:must (?:use|read|check|consult)|refer to|see|check|consult|superse\w+|replac\w+|override\w*|exceptio\w+|govern\w+|correction\w*|subject to|depends? on|listed in|set by|requires?)\b',re.I)
HIST=re.compile(r'\b(?:optional|obsolete|withdrawn|superseded by this|historical|illustration|example only|background|previous|already (?:included|incorporated)|archived?|ignore|unrelated)\b',re.I)
def key(v):return v.rstrip('.,;:?!/').lower()
def skip(rows):
    seen={key(r.get('url')or r.get('path')or'')for r in rows}
    for row in rows:
        for piece in row.get('text',[]):
            for line in re.split(r'\n|(?<=[.!?])\s+',piece):
                if HIST.search(line)or not DEP.search(line):continue
                if any(key(ref.group(0)) not in seen for ref in REF.finditer(line)):return True
    return False
