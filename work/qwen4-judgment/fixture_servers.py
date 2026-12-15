"""Catalog-faithful disposable examples for capabilities outside the trial."""
from pathlib import Path
import sys

root=Path(__file__).resolve().parents[2]/"outputs"
sys.path.insert(0,str(root/"Qwen4-local/tools"))
from local_notes import serve_mcp

if sys.argv[1]=="workspace_checks":
    from workspace_checks import TOOL_SPECS
    def check(name,args):
        if name=="list_checks":return {"checks":[]}
        raise ValueError("This temporary project has no registered checks.")
    serve_mcp("workspace_checks",TOOL_SPECS,check)
elif sys.argv[1]=="local_images":
    sys.path.insert(0,str(root/"Local-image-models"))
    from image_mcp import TOOLS
    def unavailable(name,args):raise ValueError("There is no image job in this text-only project.")
    serve_mcp("local_images",TOOLS,unavailable)
