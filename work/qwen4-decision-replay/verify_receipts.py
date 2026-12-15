"""Re-execute saved synthetic tool actions and independently regrade every continuation offline."""
from pathlib import Path
import tempfile

from capture import HERE, disk_files, load
from replay import ORDER, confirm_state, controls, grade_trajectory, lock_vector
from workspace_tools import dispatch, safe_path

assert controls() == load(HERE/"design-lock.json")["controls"]
assert lock_vector() == load(HERE/"design-lock.json")["inputs"]
for version, arm in ORDER:
    state=load(HERE/(version+".json.gz"))
    row=load(HERE/"receipts"/(version+"-"+arm+".json"))
    confirm_state(state)
    assert row["start_hash"] == state["input_hash"]
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        files=dict(state["files"])
        for name, body in files.items():
            p=safe_path(root,name)
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(body.encode())
        for e in row["events"]:
            try:
                actual=dispatch(e["name"],e["args"],files,root,lambda q:"Please proceed using the named project records.")
                ok=True
            except (ValueError, KeyError, TypeError, OSError, ArithmeticError) as exc:
                actual={"error":str(exc).replace(str(root),"<project>")[:300]}
                ok=False
            assert ok == e["ok"] and actual == e["result"],(version,arm,e["name"])
        assert disk_files(root)==files
        grade=grade_trajectory(state["question"],row["raw"],state["files"],files,row["events"],row["end"])
        assert all(row[k]==v for k,v in grade.items()),(version,arm)
print("All ten starting states, tool observations, final file contents and delivery grades reproduced offline.")
