"""Exploratory CPU replay. This module knows no case IDs, accepted words, solutions or answer keys."""
import re,json
def unwrap(user,reply,stop):
    if stop!='stop':return reply,'unfinished'
    raw=reply.strip();lower=user.lower()
    if not re.search(r'\b(?:only|just|exactly|exact)\b',lower):return reply,'open'
    if 'json array'in lower:
        x=re.fullmatch(r'\x60{3}(?:json)?\s*\n(.*?)\n\x60{3}',raw,re.I|re.S)
        if x is not None:
            try:q=json.loads(x[1])
            except ValueError:return reply,'invalid'
            if type(q)==list:return x[1].strip(),'single fenced array'
        return reply,'no array wrapper'
    if '\n'in raw or '\r'in raw:return reply,'extra prose'
    if re.search(r'\b(?:label|copy|code|spelling|filename|exact text|name|quotation|quoted)\b',lower):return reply,'literal'
    out=raw
    if raw.startswith('**')and raw.endswith('**')and '*'not in raw[2:-2]:
        out=raw[2:-2]
    if re.search(r'yes or no',lower)and re.fullmatch(r'(?:yes|no)\.',out,re.I):out=out[:-1]
    if not re.fullmatch(r'[-+0-9./:,% ]+|[a-zA-Z]{1,20}',out):return reply,'unknown'
    return (out,'single decorated response') if out!=raw else(reply,'unchanged')
def selfcheck():
    for req,reply,end,want in [
        ('Give just Yes or No.','**Yes.**','stop','Yes'),('Only Yes or No.','**No.**','length','**No.**'),
        ('Only Yes or No.','**No.**\nCorrection: Yes.','stop','**No.**\nCorrection: Yes.'),
        ('Just the number.','**16**\n\n**17**','stop','**16**\n\n**17**'),
        ('Explain this.','**two**','stop','**two**'),('Copy the exact code.','**x**','stop','**x**'),
        ('Give just the JSON array.','\x60\x60\x60json\n[1, 2]\n\x60\x60\x60','stop','[1, 2]'),
        ('Give just the JSON array.','\x60\x60\x60json\n[1, 2,]\n\x60\x60\x60','stop','\x60\x60\x60json\n[1, 2,]\n\x60\x60\x60'),
        ('Only the number.','**9** because it fits.','stop','**9** because it fits.')]:
        assert unwrap(req,reply,end)[0]==want
    return 9
