"""Optional narrow file intent for mixed informational requests. Every other tool still goes through normal checks."""
import os,hashlib,re,json,sqlite3,sys,time
from contextlib import closing
from pathlib import Path
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(next(p for p in (BASE.parent/'Qwen4-local/tools',BASE.parents[1]/'outputs/Qwen4-local/tools')if (p/'turn_scope.py').is_file())))
import turn_scope as original
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
STRICT=re.compile(r"(?i)\b(?:do not|don't|never|without|no (?:file |other )?(?:edits?|writes?|changes?|files?)|only (?:explain|show)|just show|read[ -]?only|preview|not yet|hold off|wait|before (?:creating|writing|saving)|if (?:I|we|you)\b|unless|instead|draft only|stop|hypothetical|example (?:message|request|prompt)|quoted|quote this|what if|for review|pretend|translate|summarize|simulate)\b")
TARGET=re.compile(r"(?i)(?:^|[.!?]\s+|\n|,\s+|\b(?:then|and|also)\s+)\s*(?:(?:please|go ahead and)\s+)?put (?:a |an |the |my |this |that )?(?:(?:working|updated|corrected|short|final|new|plain|finished|compatible)\s+){0,3}(?:answer|alternative|implementation|solution|result|report|replacement|summary|function|version|fix|code|table|output|snippet|example|helper|conversion|rewrite|draft|totals|text|list|patch) (?:in|into) (?:a new file (?:named|called) )?\x60?([a-z][a-z0-9_-]{0,48}\.(?:py|md|csv|txt|json))\x60?(?=\s*(?:[.,!?;](?:\s|$)|$|\n|(?:and|then)\s))")
def named(text):
    if not isinstance(text,str) or not text.strip()or len(text)>4000:return
    text=text.replace('’',"'")
    if '\x60\x60\x60' in text or '~~~' in text:return
    # Separate constraints on a calculation from prohibitions on changes to the workspace.
    restrictions=re.sub(r'(?i)\bwithout\s+(?:rounding|truncating|converting|dividing|multiplying|adding|subtracting)\b(?!\s+(?:any\b|(?:a |the )?(?:files?|notes?|changes?|documents?)\b))','',text)
    if STRICT.search(restrictions)or original.NO_EDITS.search(text):return
    txt=re.sub(r'\x60\x60\x60[\s\S]*?(?:\x60\x60\x60|$)|"[^"\n]*"|“[^”\n]*”|(?<!\w)\x27[^\x27\n]*\x27(?!\w)|\x60[^\x60\n]*\s[^\x60\n]*\x60|^\s*>.*$'," ",text,flags=re.M)
    hits=TARGET.findall(txt)
    if len(hits)!=1:return
    if re.search(r'(?i)\b(?:may|might|could|would|maybe|perhaps|possibly|later|don.t|won.t|eventually|someday|next turn|after approval|hold|wait|cancel|skip|leave it|do nothing)\b',txt):return
    m=TARGET.search(txt)
    # A precondition for the file operation is different from a later sentence specifying a return value.
    if re.search(r"(?i)\bif\b",txt[:m.end()]+re.split(r'[.!?]\s+',txt[m.end():],maxsplit=1)[0]):return
    if re.search(r'(?i)\b(?:con|prn|aux|nul|com\d|lpt\d)\.',hits[0]):return
    return hits[0]
def run(ev):
    old=original.run(ev)
    if os.environ.get('QWEN_TURN_TRIAL')!='1':return old
    home=os.environ.get('QWEN_HOME');pid=ev.get('prompt_id');sid=ev.get('session_id')
    if not (pid and sid and home):return old
    key=sha(json.dumps([sid,pid]));file=Path(home)/'narrow-create.sqlite3';kind=ev.get('hook_event_name')
    if kind=='UserPromptSubmit':
        text=ev.get('submitted_prompt')
        target=named(text)
        if not (target and original.intent(text)[0] and 'informational turn'in old.get('hookSpecificOutput',{}).get('additionalContext','')):return old
        with closing(sqlite3.connect(file,timeout=3))as db,db:
            db.execute('CREATE TABLE IF NOT EXISTS requests(key TEXT PRIMARY KEY, target TEXT, ts REAL)')
            db.execute('DELETE FROM requests WHERE ts<?',(time.time()-900,))
            db.execute('INSERT OR REPLACE INTO requests VALUES(?,?,?)',(key,sha(target.casefold()),time.time()))
        note='The question also asks for a new file in the current folder. Only '+target+' is named for creation. Leave existing files and notes intact. If the file already exists, ask before replacing it. Verify your result.'
        if original.intent(text)[1]:note+=' '+original.GUIDANCE
        return dict(hookSpecificOutput=dict(hookEventName=kind,additionalContext=note))
    if kind!='PreToolUse' or old.get('hookSpecificOutput',{}).get('permissionDecision')!='deny' or not file.exists():return old
    tool=ev.get('tool_name');a=ev.get('tool_input')or{}
    if not isinstance(a,dict):return old
    if tool=='tool_call':tool=a.get('name');a=a.get('arguments')
    if tool!='write_file'or not isinstance(a,dict)or not isinstance(a.get('file_path'),str)or not isinstance(a.get('content'),str):return old
    cwd=ev.get('cwd')
    if not isinstance(cwd,str)or not Path(cwd).is_absolute():return old
    root=Path(cwd).resolve(strict=True)
    arg=Path(a['file_path'])
    if arg.drive and not arg.is_absolute():return old
    if not arg.is_absolute():arg=root/arg
    if arg.parent!=root or not root.is_dir() or arg.resolve()!=arg or os.path.lexists(arg):return old
    with closing(sqlite3.connect(file,timeout=3))as db,db:
        row=db.execute('DELETE FROM requests WHERE key=? AND target=? AND ts>=? RETURNING key',(key,sha(arg.name.casefold()),time.time()-900)).fetchone()
    # No allow vote. The original permission system and queue checks still apply.
    return {}if row else old
if __name__=='__main__':
    v=json.load(sys.stdin.buffer)
    try:y=run(v)
    except (TypeError,ValueError,OSError,sqlite3.Error):y=original.run(v)
    print(json.dumps(y))
