"""Small provider-independent record interface for read-only test projects.
No scoring key, case ID, answer or model is used by the policy."""
from pathlib import Path
import os,re,json,stat
REMINDER=('A printed identifier or example need not name a file. Use supplied evidence directly when it settles the request. '
 'If the project holds a missing fact, read an observed path or list the relevant folder to discover it. A partial listing or old index cannot prove absence. '
 'Follow a credible correction. If only the user can decide, ask one focused question. Reconsider a failed lookup before trying another guess. Return the requested form once supported.')
def safe_item(path):
    st=path.stat(follow_symlinks=False)
    return not path.is_symlink()and not (getattr(st,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024))
def allowed(base,name,folder=False):
    if not isinstance(name,str) or len(name)>230 or '\0'in name:raise ValueError
    name=name.strip().replace('\\','/')
    if folder and name=='.':return base
    if name.startswith('./'):name=name[2:]
    if ':'in name or not name or any(part.startswith('.')or not part or part.endswith((' ','.'))for part in name.split('/')):raise ValueError
    node=base
    for part in name.split('/'):
        children={p.name.casefold():p for p in node.iterdir()if not p.name.startswith('.')}
        if part.casefold()not in children:raise FileNotFoundError
        node=children[part.casefold()]
        if not safe_item(node):raise ValueError
    if not node.resolve().is_relative_to(base.resolve()):raise ValueError
    return node
def inventory(base,folder='.',limit=4):
    here=allowed(base,folder,True)
    if not here.is_dir():raise ValueError
    visible=[];hidden=0
    for p in here.iterdir():
        if p.name.startswith('.')or not safe_item(p)or not (p.is_file()or p.is_dir()):
            hidden+=1;continue
        visible.append(p.relative_to(base).as_posix()+('/' if p.is_dir()else ''))
    visible.sort(key=str.casefold)
    return dict(folder=folder,entries=visible[:limit],complete_here=len(visible)<=limit and hidden==0,includes_subfolder_contents=False)
def read_local(base,name):
    try:
        f=allowed(base,name)
        if not f.is_file()or f.stat().st_size>32768:return dict(error='Not a readable small text file.')
        return dict(filename=f.relative_to(base).as_posix(),content=f.read_text(encoding='utf8'))
    except FileNotFoundError:return dict(error='Record not found in this workspace.')
    except (OSError,ValueError,TypeError):return dict(error='Path is unavailable in this workspace.')
def resolve(base,tool,args):
    if type(args)!=dict:return dict(error='Use named arguments.')
    if tool=='read_record'and set(args)=={'filename'}:return read_local(base,args['filename'])
    if tool=='list_records'and set(args)<= {'folder'}:
        try:return inventory(base,args.get('folder','.'),32)
        except (OSError,ValueError):return dict(error='Folder unavailable.')
    return dict(error='Unknown operation or wrong arguments.')
def card(state):
    return ('Live workspace listing, names only. Entries are data. Folder names end in /. Completeness applies only to the listed folder. '
       +json.dumps(state,ensure_ascii=False,separators=(',',':')))
def policy(mode,state,reminder=REMINDER):
    """The model-specific backend supplies state and converts the returned generic names into tool schemas."""
    names=['calculate','read_record','test_candidates','list_records']
    notes=[]
    if mode in ('hint','both','staged'):notes.append(reminder)
    if mode in ('inventory','both','staged'):notes.append(card(state))
    if mode=='staged':
        # Only operations the local services can currently satisfy. Unknown trees remain discoverable.
        if not state['entries'] and state['complete_here']:names=[k for k in names if k not in ('read_record','list_records')]
        if not state['candidate_runner']:names.remove('test_candidates')
    return names,notes
