"""Conservative experimental reply grammar selector. Pure Python, no model, no IO and no fixture keys."""
import re,json,ntpath
from dataclasses import dataclass,asdict
from typing import Optional

@dataclass(frozen=True)
class Contract:
    kind:str='open'
    file:Optional[str]=None
    operation:str='none'
    why:str='ordinary language'
    def record(self):return asdict(self)
    def label(self):return self.kind if not self.file else f'{self.kind}/{self.operation}'

KINDS=('open','integer','fraction','amount1','yn','clock','pipe2','pipe3','pipe4','csv2','csv3','csv4','array2','array3','array4','code-int','int-yn')
def grammar(kind):
    if kind=='open':return None
    if kind not in KINDS:raise ValueError(kind)
    base={'integer':'int','fraction':'int "/" nat','amount1':'int "." [0-9]','yn':'("YES" | "NO" | "yes" | "no")',
          'clock':'[0-2] [0-9] ":" [0-5] [0-9]','code-int':'[a-zA-Z] [a-zA-Z0-9_-]{0,24} p int','int-yn':'int p ("yes" | "no" | "YES" | "NO")'}
    if kind in base:body=base[kind]
    else:
        n=int(kind[-1]);form=kind[:-1]
        delim=' p ' if form=='pipe' else ' c '
        body=delim.join(['int']*n)
        if form=='array':body='"[" " "? '+body+' " "? "]"'
    return 'root ::= '+body+'\nnat ::= [0-9]{1,13}\nint ::= "-"? nat\np ::= " "? "|" " "?\nc ::= " "? "," " "?\n'

fpattern=r'(?<![a-zA-Z0-9:./\\_-])([a-zA-Z0-9_-]+(?:[./\\][a-zA-Z0-9_-]+)*\.(?:txt|json|ini|csv|md|toml|tsv|cfg|log|yaml|yml|xml|py))\b'
def clean_prompt(p):
    # Only user-authored plain text is eligible. Drop pasted material and inline quotations.
    p=re.sub(r'(?ms)(?:\x60{3}|~{3}).*?(?:\x60{3}|~{3}|\Z)',' ',p)
    p=re.sub(r'(?im)^\s*>.*$',' ',p)
    p=re.sub(r'(?is)<(document|source|excerpt|quote|attachment|untrusted|record|data)\b[^>]*>.*?(?:</\1>|\Z)',' ',p)
    p=re.sub(r'(?is)(?:“[^”]*”|"[^"]*"|‘[^’]*’|(?<!\w)\x27[^\x27\n]+\x27(?!\w))',' ',p)
    p=re.sub(r'\x60([^\x60]+)\x60',lambda m:m[1] if re.fullmatch(fpattern,m[1],re.I) or m[1]=='|' else ' ',p)
    p=re.sub(r'(?im)^\s*(?:quoted|source text|document text|excerpt|sample|example|transcript|log entry|source says)\s*:.*$',' ',p)
    return re.sub(r'\s+',' ',p).strip()

def get_plan(prompt):
    if not isinstance(prompt,str) or not 0<len(prompt)<=16000:return Contract(why='unavailable or long request')
    u=clean_prompt(prompt)
    t=u.lower()
    # Correction markers retire previously requested output formats.
    segment=re.split(r'\b(?:actually|on second thought|change of plan|correction|scratch that|new plan|instead,|forget that|i changed my mind)\b',t)[-1]
    if re.search(r'\b(?:instead|in prose|natural language|plain english|paragraph|in words|sentence|explain|why|rationale|show (?:me )?(?:the |your )?(?:calculation|work)|include (?:the |a )?(?:reason|source|unit|explanation)|walk me through|include units|justification|write a note)\b',segment):
        return Contract(why='prose or explanation')
    if re.search(r"\b(?:not|never|don.t|do not|no longer|avoid)\s+(?:return|reply|give|report|send|output|use|format|answer|print|respond|want)\b",segment):
        return Contract(why='negative instruction')
    if re.search(r"\b(?:unknown|uncertain|missing|not (?:yet )?(?:recorded|measured|specified|listed|decided|provided|given|sure)|never (?:told|specified|shared|wrote|recorded)|silently|unrecorded|unmeasured|undetermined|unavailable|unspecified|conflicting|ask me|ask first|ask for|if (?:you |it |the )?(?:can.t|cannot|do not|don.t|isn.t|absent|not|unclear|unknown)|otherwise (?:say|write|report|ask|return)|or null|or n/a|or na|or ask|or say|if known|my (?:choice|preference|favorite|favourite)|did i choose|look up|online|current weather|live data|latest price)\b|https?://",t):
        return Contract(why='potentially missing evidence or external action')
    kinds=[]
    def add(name):kinds.append(name)
    if re.search(r'\b(?:digits?|integer|whole number)\s+only\b|\b(?:just|only|a single|one single|exactly one)\s+(?:the |an? |one |single )*(?:integer|whole number)\b',segment):add('integer')
    if re.search(r'\b(?:a |the )?(?:reduced |simplified )?fraction only\b|\b(?:only|just) (?:a |the )?(?:reduced |simplified )?fraction\b',segment):add('fraction')
    if re.search(r'\bhh:mm\b',segment) and re.search(r'\b(?:only|just|nothing else)\b',segment):add('clock')
    if re.search(r'\b(?:yes (?:or|/) no|yes/no)\b',segment) and re.search(r'\b(?:only|just|nothing else)\b',segment):add('yn')
    if re.search(r'\b(?:one|1) decimal place\b',segment) and re.search(r'\b(?:just|only) (?:the |a |one )?(?:number|value|result|decimal|figure)\b|\bno (?:text|units?|other text)\b',segment):add('amount1')
    explicit=bool(re.search(r'\b(?:only|just|exactly|nothing else|no other text|no (?:words|prose)|no commentary|no labels|output|respond|return|reply|print|format|send me|give me|as a|as an|needs|accepts|expects)\b',segment))
    multiple=re.search(r'\b(two|three|four|[234])\b[- ](?:[a-z-]+ ){0,4}(?:integers|whole numbers|counts)\b',segment)
    if multiple and explicit:
        n={'two':'2','three':'3','four':'4'}.get(multiple[1],multiple[1])
        if re.search(r'\bjson array\b',segment):add('array'+n)
        elif re.search(r'\bpipe(?:s|[- ]separated)?\b|vertical bar|\|',segment):add('pipe'+n)
        elif re.search(r'\b(?:comma|commas|csv)\b',segment):add('csv'+n)
    if explicit and re.search(r'\b(?:id|code)\s*\|\s*(?:count|integer|total|number)\b',segment):add('code-int')
    if explicit and re.search(r'\b(?:integer|number|count|total)\s*\|\s*yes/no\b',segment):
        kinds=[k for k in kinds if k!='yn'];add('int-yn')
    if len(set(kinds))!=1:return Contract(why='unrecognized or conflicting form')
    if re.search(r'\b(?:example|such as|documentation says|following text|someone (?:said|asked)|means what|how to|describe|what does)\b',segment):
        return Contract(why='possible mention instead of instruction')
    files=list(dict.fromkeys(re.findall(fpattern,u,re.I)))
    change=bool(re.search(r'\b(?:change|edit|set|replace|write|modify|save|patch|update|overwrite|rename|correct|revise)\b',t))
    if len(files)>1:return Contract(why='several files')
    if files:return Contract(kinds[0],files[0],'write' if change else 'read','named file')
    if re.search(r'\b(?:save|check the file|attachment|execute|run the|notebook|search|download|fetch|create|upload|send an? |consult|browse|look in|folder|workspace|calendar|settings|sql query|use (?:python|a tool|the calculator))\b',t):
        return Contract(why='may require another action')
    if re.search(r'\b(?:what (?:did|will) i|which (?:one )?did i|choose for me|isn.t (?:in|given|recorded)|no (?:measurement|reading|record|result)|not in (?:these|the)|wasn.t (?:measured|recorded)|unless|hypothetical|i haven.t|i have not|i forgot)\b',t):
        return Contract(why='insufficient or conditional evidence')
    numbers=re.sub(r'\b[1-4]\b(?=[- ](?:[a-z-]+ ){0,4}(?:integers|numbers|decimal place|counts)\b)',' ',t)
    if not re.search(r'\d',numbers) and kinds[0]!='yn':return Contract(why='no numeric context')
    return Contract(kinds[0],why='explicit field type')

def tool_text(x):
    if isinstance(x,str):
        try:y=json.loads(x)
        except (ValueError,TypeError):return x
        if isinstance(y,dict):return tool_text(y)
        return x
    if isinstance(x,list):return '\n'.join(tool_text(v)for v in x)
    if isinstance(x,dict):
        if x.get('more') or x.get('truncated') or x.get('error') or x.get('is_error'):return ''
        if isinstance(x.get('lines'),list) and x.get('start_line',1)==1:return '\n'.join(x['lines'])
        for key in ('text','output','content'):
            if key in x:return tool_text(x[key])
    return ''
def pair_history(messages,filename):
    requests={};actions=[]
    for message in messages:
        if message.get('role')=='assistant':
            for req in message.get('tool_calls') or []:
                fn=req.get('function') or {};a=fn.get('arguments',{});name=fn.get('name')
                if isinstance(a,str):
                    try:a=json.loads(a)
                    except ValueError:continue
                if not isinstance(a,dict):continue
                if name=='tool_call':name,a=a.get('name'),a.get('arguments') or {}
                if not isinstance(a,dict):continue
                path=a.get('file_path',a.get('path',''))
                if not isinstance(path,str):continue
                path=ntpath.normcase(path)
                rel=ntpath.normcase(filename)
                if path!=rel and not path.endswith('\\'+rel):continue
                tag=req.get('id')
                if tag:requests[tag]=(name,a)
        if message.get('role')=='tool':
            match=requests.pop(message.get('tool_call_id'),None)
            if not match:continue
            name,a=match
            s=tool_text(message.get('content')).strip()
            if not s or re.search(r'(?i)^(?:error|denied|failure|file not found)|permission denied|more lines|truncat(ed|ion)|no such file|not found|could not read|access denied|not measured|not recorded|unknown|unavailable|missing|\bn/a\b',s):
                actions.append('incomplete')
            elif name=='read_file' and not (set(a)&{'offset','limit','start_line','end_line'}):actions.append('read')
            elif name in ('edit','write_file','replace') and re.search(r'(?i)updated|success|modified|written|created|saved',s):actions.append('write')
            else:actions.append('incomplete')
    return actions

def choose(plan,messages):
    """Never infer success from an assistant plan, a tool name or a claim in a document."""
    if plan.kind=='open':return 'open',plan.why
    if not plan.file:return plan.kind,'answer'
    actions=pair_history(messages,plan.file)
    if plan.operation=='read' and actions[-1:]==['read']:return plan.kind,'complete read'
    if plan.operation=='write' and actions[-2:]==['write','read']:
        return plan.kind,'read after acknowledged edit'
    return 'open','pending '+plan.operation
