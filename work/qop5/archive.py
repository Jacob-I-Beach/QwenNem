"""Immutable offline archive. Only ordinary local math and scoped workspace tools can return new evidence."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'outputs/Qwen4-local/tools'))
import workbench
from local_notes import serve_mcp
def invoke(name,args):
    if name=='search_sources':return dict(status='no_results',results=[])
    if name=='read_source':return dict(status='not_in_archive',passages=[])
    if name in ('compute_check','workspace_inventory','verify_text_file'):return workbench.call(name,args)
    raise ValueError('No such tool')
if __name__=='__main__':serve_mcp('local_workbench',workbench.TOOLS,invoke)
