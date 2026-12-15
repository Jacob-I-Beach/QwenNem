from pathlib import Path
import json
import numpy as np
from study import HERE, OUT, capture, get, gpu_slot, put, sha, weights_setup

def main():
    weights_setup()
    dst=HERE/"calibration"
    dst.mkdir(exist_ok=True)
    cases=[
        {"id":"cal-number","messages":[{"role":"user","content":"A basket holds 4 blue tiles and 7 amber tiles. Give their combined count as a number only."}],"target":"11"},
        {"id":"cal-brief","messages":[{"role":"user","content":"Name the weekday that follows Monday. Reply with one word."}],"target":"Tuesday"},
        {"id":"cal-change","messages":[{"role":"user","content":"Use the updated header: the current label is JUNIPER. Return just the label."}],"target":"JUNIPER"},
    ]
    items=dst/"inputs.jsonl";items.write_text("".join(json.dumps(c)+"\n" for c in cases),encoding="utf-8")
    with gpu_slot("calibration"):
        a=capture(items,dst/"base",positions=10)
        b=capture(items,dst/"zero",binding=HERE/"initial/zero.json",positions=10)
    assert a==b
    output={}
    for n in ("features.f32","positions.jsonl","output-rows.bin","items.jsonl"):
        output[n]={"base":sha(dst/"base"/n),"zero":sha(dst/"zero"/n)}
    X=np.fromfile(dst/"base/features.f32","<f4").reshape(-1,18688)
    x,lo,gates,h=np.split(X,[8192,8448,16640],axis=1)
    approx=(x.reshape(-1,4,2048)/(1+np.exp(-np.clip(gates,-80,80))).reshape(-1,4,2048)).mean(axis=1)
    maxerr=float(np.max(abs(approx-h)))
    exact=all(v["base"]==v["zero"] for v in output.values())
    put(OUT/"identity-check.json",{"capture":a,"identity_hashes":output,"byte_identical":exact,"reconstructed_mixer_max_abs_error":maxerr})
    assert maxerr<3e-4, maxerr
    if not exact:raise RuntimeError("The untouched tensor and the zero-change overlay disagree")
    print("No-op tensor, native logits, and features matched;",len(X),"predictions; mix max error",maxerr)

if __name__=="__main__":main()
