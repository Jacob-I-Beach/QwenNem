from pathlib import Path
import hashlib
import json
import random
import secrets
import subprocess
import time

from continue_run import APP,FLAGS
from grade_code import Grader
from run_public import DATA

ISSUE="""# Incorrect reservation totals after replays

The shipping dashboard receives line revisions out of order and can receive a message twice. Fix reservedUnits in reservation.py. Each event has line, revision (a nonnegative integer), state, and units. The valid state strings are exactly "reserved", "cancelled", and "draft". For a given line, use the highest non-draft revision. If two eligible messages have the same revision, keep the first received. A winning "reserved" event contributes its units. A winning "cancelled" event contributes zero even if it retains the old quantity. Drafts never participate. The answer is the total reserved units across all lines. Keep the caller's events in their original order.

Example: line A revision 3 reserves 8. A replay of revision 1 reserves 2. Line B revision 4 is a cancellation carrying an old quantity of 5. The correct total is 8.
"""
INITIAL="""class Solution:
    def reservedUnits(self, events):
        last = {}
        for event in events:
            if event['state'] != 'draft':
                last[event['line']] = event['units']
        return sum(last.values())
"""

def cases():
    rng=random.Random(88231);out=[]
    for i in range(24):
        events=[]
        for _ in range(i+2):
            events.append(dict(line=rng.choice("ABCD"),revision=rng.randrange(5),
                               state=rng.choice(["reserved","reserved","cancelled","draft"]),units=rng.randrange(12)))
        group={}
        for event in events:
            if event["state"]!="draft":group.setdefault(event["line"],[]).append(event)
        chosen=[max(items,key=lambda e:e["revision"]) for items in group.values()]
        out.append({"args":[events],"want":sum(e["units"] for e in chosen if e["state"]=="reserved")})
    return out

def main():
    name="fixture-"+secrets.token_hex(4)
    root=APP/"workspace"/name;root.mkdir(parents=True)
    (root/"ISSUE.md").write_text(ISSUE,encoding="utf-8");code=root/"reservation.py";code.write_text(INITIAL,encoding="utf-8")
    prompt="Pick up the issue in ISSUE.md. Inspect the project, fix reservation.py and leave the change on disk. Briefly report the change. Do not modify ISSUE.md."
    route=DATA/f"qwen-code-patch-network-{int(time.time())}.jsonl"
    cmd=["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-File",str(APP/"Local Qwen Code.ps1"),"-Prompt",prompt,"-RouteLog",str(route),"-FixtureName",name]
    result=subprocess.run(cmd,capture_output=True,timeout=510,creationflags=FLAGS)
    stdout=result.stdout.decode("utf-8","replace");stderr=result.stderr.decode("utf-8","replace")
    (DATA/"qwen-code-patch-raw.jsonl").write_text(stdout,encoding="utf-8")
    (DATA/"qwen-code-patch-stderr.txt").write_text(stderr,encoding="utf-8")
    events=[]
    for l in stdout.splitlines():
        try:events.append(json.loads(l))
        except ValueError:pass
    grader=Grader();bank=cases();new=code.read_text(encoding="utf-8-sig")
    original=grader.check(INITIAL,"reservedUnits",bank,preserve_inputs=True);after=grader.check(new,"reservedUnits",bank,preserve_inputs=True)
    audit=[json.loads(l) for l in route.read_text(encoding="utf-8").splitlines()] if route.exists() else []
    calls=[c.get("name") for e in events if isinstance(e,dict) for c in (e.get("message",{}).get("content",[]) if isinstance(e.get("message"),dict) and isinstance(e["message"].get("content"),list) else []) if isinstance(c,dict) and c.get("type")=="tool_use"]
    record={"fixture":name,"returncode":result.returncode,"changed":INITIAL!=new,"before":original,"after":after,
            "issue_preserved":(root/"ISSUE.md").read_text(encoding="utf-8")==ISSUE,
            "tools":calls,"route":audit,"final":next((e.get("result") for e in reversed(events) if e.get("type")=="result"),None),
            "sha256_before":hashlib.sha256(INITIAL.encode()).hexdigest(),"sha256_after":hashlib.sha256(new.encode()).hexdigest()}
    (DATA/"qwen-code-patch.json").write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding="utf-8")
    print('Client patch',record['changed'],original['passed'],after['passed'],after['total'],calls,flush=True)

if __name__=="__main__":main()
