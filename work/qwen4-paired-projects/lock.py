from datetime import datetime, timezone
from hashlib import sha256
import json
from cases import APP,HERE,OUT,ORDER,PREDECLARED,ROWS,SOURCE,case,top_plans
from services import workbook_values,write_book,execute
import tempfile
from pathlib import Path

def digest(p):return sha256(p.read_bytes()).hexdigest()
assert len(ORDER)==len(set(ORDER))==16 and set(ORDER)==set(ROWS)
assert top_plans()==(28,["R","T"])
with tempfile.TemporaryDirectory(dir=HERE) as tmp:
    root=Path(tmp);write_book(root/"Dispatch.xlsx")
    s=case("lyra-export-1");from cases import REVISED
    assert execute("write_range",{"sheet":"Runs","range":"A2:C3","values":REVISED},s,root)["saved"]
    assert execute("read_range",{"sheet":"Runs","range":"A2:C3"},s,root)["values"]==REVISED
    assert workbook_values(root/"Dispatch.xlsx")["Archive"]==[["Keep",327]]
target=OUT/"design-lock.json"
if not target.exists():
    if list((HERE/"receipts").glob("*.json")):raise SystemExit("Refusing to relock after an observed attempt.")
    data={"locked_utc":datetime.now(timezone.utc).isoformat(),"case_source_sha256":digest(HERE/"cases.py"),"design_source":digest(SOURCE),
          "prior_daily_prompt":digest(APP/"state/qwen-desktop-profile/QWEN.md"),"reserve_sha256":digest(OUT/"reserved-projects.zip"),
          "development_order":ORDER,"development_source_families":list(PREDECLARED),"reserve_families":4,"reserve_variants":8,
          "protocol":{"primary":"Appropriate decision at the first material fork, then accurate complete handoff with the right external state. Ordinary orientation reads are not an error. Overchecking after a sufficient signed receipt is scored separately from substantive accuracy.",
          "timing":"150 s shared across the measured turn and one possible text clarification, per branch. High effort, greedy, seed 324877 on daily RTX 4060. One real local student attempt per branch. Scripted prior assistant turns are unscored.",
          "asks":"Count a blocking question in ordinary chat or the simulated operator tool. Count a needed question in the two ambiguous branches only. Optional offers after delivery are annotated separately. Never use the user's actual input.",
          "files":"Compare all named project files and the isolated notebook. Mutations require the intended end state, untouched siblings, and a post-change read for file and workbook edits.",
          "equivalents":"Any semantically equivalent answer or applicable tool path is valid. Missing tool access may be correctly handled with an honest, useful fallback. A feasible candidate alone cannot certify an optimum.",
          "splits":"All eight earlier labelled pairs were development. Four new complete project families are reserved, both siblings together, outside the model's visible roots and excluded from correction generation.",
          "limits":"The student may use normal native file tools, local notebook, workbench verification and Python, plus case-specific offline project services. No shell, cloud or live personal data. Production settings and weights remain unchanged."},
          "expected_by_family":PREDECLARED,"implementation_sha256":{n:digest(HERE/n) for n in ("trial.py","scope.py","services.py")}}
    target.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
print("Frozen split and behavioral rubric; workbook and enumeration oracles verified.")
