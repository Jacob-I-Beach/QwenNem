"""Prepare anonymized, closed-book scoring packets with no treatment or telemetry fields."""
import hashlib
import hmac
import os
from pathlib import Path
import random
import sys
from common import HERE,catalog,get,put

GRADE=HERE/"grading"

def blind_key(trial,secret):
    return hmac.new(secret,trial.encode(),hashlib.sha256).hexdigest()[:14]

def pack(wave):
    GRADE.mkdir(exist_ok=True)
    sealed=GRADE/"blind-salt.bin"
    if not sealed.is_file():sealed.write_bytes(os.urandom(32))
    cases=catalog()
    selected=[x for x in get(HERE/"lock.json")["order"] if x["period"]==wave]
    if len(selected)!=12 or any(not (HERE/"runs"/(x["trial"]+".json")).is_file() for x in selected):
        raise RuntimeError("The wave has not finished")
    packet=[]; mapping={}
    for record in selected:
        run=get(HERE/"runs"/(record["trial"]+".json"))
        case=cases[run["case"]]
        if case["domain"]=="code":continue
        blind=blind_key(record["trial"],sealed.read_bytes())
        mapping[blind]=record["trial"]
        outputs={name:run["cutoff_files"].get(name) for name in run["changed"]}
        packet.append({"response_id":blind,"case_id":case["id"],"reply":run["answer"],"changed_files_at_close":outputs})
    random.Random(wave+7119).shuffle(packet)
    put(GRADE/f"wave-{wave}.json",packet); put(GRADE/f"mapping-{wave}.json",mapping)
    print("Prepared",len(packet),"blinded answers for wave",wave)

if __name__=="__main__":pack(int(sys.argv[1]))
