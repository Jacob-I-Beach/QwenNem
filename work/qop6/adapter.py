"""Native Qwen Code hook registration for an explicitly supplied research profile."""
from pathlib import Path
import sys,copy
def install_in_copy(cfg,script,mode,python=None):
    assert mode in ('A','P','E')
    cfg=copy.deepcopy(cfg)
    if mode=='A':return cfg
    hook={'type':'command','command':python or sys.executable,'args':['-I','-B',str(Path(script).resolve()),'guide-state' if mode=='E'else 'guide'],'timeout':5}
    names=['UserPromptSubmit']+(['PostToolUse','PostToolUseFailure'] if mode=='E'else [])
    for name in names:
        group={'matcher':'.*','hooks':[hook]}
        slots=cfg.setdefault('hooks',{}).setdefault(name,[])
        if group not in slots:slots.append(group)
    return cfg
