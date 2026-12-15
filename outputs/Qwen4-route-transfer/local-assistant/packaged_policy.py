from pathlib import Path
import json
import route_policy as rp
from assistant_runtime import digest
DATA=json.loads(Path(__file__).with_name("policy.json").read_text(encoding="utf8"))
RECOMMENDATION=DATA["recommendation"]
CLEAN_DEFAULT=DATA["clean_default"]
def feature_row(q,inv):
    x=rp.signals(q,inv)
    return [float(x[k]) for k in sorted(x)]


def predict(model,features):
    z=[(x-b)/s for x,b,s in zip(features,model["means"],model["scale"])]
    scores=[b+sum(w*v for w,v in zip(coef,z)) for b,coef in zip(model["base"],model["coefficients"])]
    return model["routes"][max(range(len(scores)),key=lambda i:scores[i])]


def family(question,inventory):
    x=rp.signals(question,inventory)
    if x["save"] or x["choice"]:return "actions"
    if x["source"] or x["authority"]:return "evidence"
    if x["math"] or x["digits"]:return "numbers"
    return "actions"

def choose(q,inventory):
    return predict(DATA["model"],feature_row(q,inventory))

def choose_delivered(q,inventory):
    return predict(DATA["delivered_model"],feature_row(q,inventory))

def lesson(q,inventory):
    kind=family(q,inventory)
    if kind not in DATA["active"]:
        return ""
    rows=DATA["bank"][kind]
    return rows[int(digest(q)[:12],16)%len(rows)]["lesson"]
