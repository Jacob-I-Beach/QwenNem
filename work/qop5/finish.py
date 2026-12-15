"""Experimental late reply cleanup. Never selects a tool or an answer value."""
import re,json
from selector import get_plan,choose,Contract,KINDS
def requested(prompt):
    # Detect only a machine-readable reply. Any ambiguity leaves the answer in ordinary prose.
    t=prompt.casefold().replace('’',"'")
    if re.search(r'\b(if (?:supported|available|known|possible)|not supplied|no way|no access|offline|cannot (?:know|read|tell|determine)|not enough|i (?:didn.t|haven.t)|unreported|unreadable|if .{0,55}(?:missing|absent|unclear|unknown)|without (?:an? )?(?:estimate|guess)|guess|unclear)\b',t):
        return Contract(why='possible gap')
    return get_plan(prompt)
def strip_mark(line):
    x=line.strip()
    for _ in range(2):
        for mark in ('**','__',chr(96)):
            if len(x)>2*len(mark) and x.startswith(mark) and x.endswith(mark):
                x=x[len(mark):-len(mark)].strip()
    return x
def canonical(kind,x):
    x=strip_mark(x)
    if len(x)>192:return None
    number=r'-?(?:0|[1-9][0-9]{0,11})'
    if kind in ('integer','fraction','clock','amount1','yn'):
        pattern={'integer':number,'fraction':number+r'\s*/\s*[1-9][0-9]{0,11}',
           'clock':r'(?:[01]\d|2[0-3]):[0-5]\d','amount1':number+r'\.[0-9]','yn':r'(?:yes|no)'}[kind]
        if re.fullmatch(pattern,x,re.I):return re.sub(r'\s','',x)
    elif kind.startswith('array'):
        if not re.fullmatch(r'\[[0-9,\- \t]+\]',x):return None
        try:values=json.loads(x)
        except (ValueError,RecursionError):return None
        if type(values)==list and len(values)==int(kind[-1]) and all(type(n)==int and abs(n)<10**12 for n in values):
            return json.dumps(values,separators=(',',':'))
    elif kind.startswith(('csv','pipe')):
        sep=',' if kind.startswith('csv')else '|'
        parts=[s.strip()for s in x.split(sep)]
        if len(parts)==int(kind[-1]) and all(re.fullmatch(number,s)for s in parts):return sep.join(parts)
    elif kind=='code-int' and re.fullmatch('[A-Za-z][a-zA-Z0-9_-]{0,24}'+r'\s*\|\s*'+number,x):
        return re.sub(r'\s*\|\s*',' | ',x)
    elif kind=='int-yn' and re.fullmatch(number+r'\s*\|\s*(?:yes|no)',x,re.I):
        return re.sub(r'\s*\|\s*',' | ',x)
    return None
def finish(text,kind,ended='stop',action=False):
    """Return original or a single unambiguous first record. Never fill in a missing field."""
    def keep(reason):return {'mode':'original','reason':reason,'text':text}
    if action or ended!='stop' or not text.strip() or kind=='open':return keep('open, incomplete or tool turn')
    fence=chr(96)*3
    raw=text.strip()
    if raw.startswith(fence) and raw.endswith(fence) and raw.count(fence)==2:
        raw=re.sub(r'^(?:json|txt|text|csv|plaintext)\s*\n','',raw[3:-3].strip(),flags=re.I).strip()
    lines=raw.splitlines()
    if not lines:return keep('empty')
    v=canonical(kind,lines[0])
    if v is None:return keep('no self-contained first record')
    rest='\n'.join(lines[1:]).strip()
    if rest:
        if len(rest)>1200 or fence in rest or '?'in rest or '<'in rest or re.search(r'(?i)\b(?:correction|corrected|correcting|mistake|wrong|actually|revised|rather|however|but|unless|assuming|possibly|probably|uncertain|cannot|maybe|unknown|missing|estimated?|instead|alternative|wait|conflict|invalid|approximate(?:ly)?|depends|failed|should be|must be|final answer|not sure|not (?:true|correct|valid)|could be|error|oops|update|disagree|exclude this|ignore|replace|different|not yet|need (?:a|to)|only if)\b',rest):
            return keep('qualification or potential correction')
        for line in lines[1:]:
            alt=canonical(kind,line)
            if alt is not None and v!=alt:return keep('conflicting record')
        # Refuse an embedded second record, even one prefixed with a label.
        sep='|' if kind in ('code-int','int-yn') or kind.startswith('pipe') else ',' if kind.startswith('csv') else None
        if sep and (sep=='|' and sep in rest or sep==',' and re.search(r'-?\d+\s*,\s*-?\d+',rest)):
            return keep('possible second record')
        if kind.startswith('array') and '[' in rest:return keep('possible second array')
        if kind=='clock' and any(z!=v for z in re.findall(r'\b\d{1,2}:\d{2}\b',rest)) and v not in rest:return keep('multiple times')
        if re.search(r'(?i)\b(?:answer|result|output|verdict|total|conclusion)\s*[:=]',rest):return keep('possible restatement')
        if kind in ('integer','yn') and not re.search(r'(?<!\w)'+re.escape(v)+r'(?!\w)',rest,re.I):return keep('short value lacks corroboration')
    if text.strip()==v:return keep('already clean')
    return {'mode':'rendered','reason':'isolated opening' if rest else 'removed wrapper','text':v}
def test():
    probes=0
    examples=dict(integer='8',fraction='5/9',clock='21:59',amount1='9.4',yn='YES',pipe2='21|16',pipe3='3|4|7',pipe4='0|2|3|5',csv2='3,5',csv3='1,2,3',csv4='1,2,3,4',array2='[2,3]',array3='[4,5,6]',array4='[3,4,5,6]',**{'code-int':'BOX4 | 5','int-yn':'52 | no'})
    for k,v in examples.items():
        for a in ['**'+v+'**',chr(96)+v+chr(96),chr(96)*3+'\n'+v+'\n'+chr(96)*3]:
            assert finish(a,k)['text']==v
            assert finish(a,k,action=True)['text']==a and finish(a,k,'length')['text']==a
            assert finish(a,'open')['text']==a
            for tail in ('\nCorrection: wrong record.','\nThe result depends on missing data.','\nWait, this was an estimate.','\nAsk the coordinator?'):
                assert finish(a+tail,k)['text']==a+tail
            probes+=8
    for k,x in [('integer','**18**\n14'),('csv2','2,3\n7,9'),('array2','[2,4]\n[1,2]'),('pipe2','5|7\nRemainder 7|9'),('clock','30:81'),('fraction','8/0'),('integer','5\nThe final answer is 9.')]:
        assert finish(x,k)['mode']=='original';probes+=1
    return probes
if __name__=='__main__':print(test())
