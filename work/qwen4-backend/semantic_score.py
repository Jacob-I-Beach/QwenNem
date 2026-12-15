"""Secondary project-level measure. Preserve literal field scores and credit unambiguous arithmetic synonyms."""
import json
import re
from packets import grade

def semantic_grade(answer,gold):
    obj={}
    for m in re.finditer(r"\{",answer):
        try:d=json.JSONDecoder().raw_decode(answer[m.start():])[0]
        except (ValueError,TypeError):continue
        if isinstance(d,dict) and set(gold)&set(d):obj=d;break
    for title in gold:
        record=obj.get(title)
        if not isinstance(record,dict):continue
        values=[v for k,v in record.items() if k.lower().replace(" ","_") in ("packets","complete_packets")]
        if values and all(type(v) is int and v==values[0] for v in values):
            record["packets"]=values[0]
        elif values:
            record.pop("packets",None)
    return grade(json.dumps(obj),gold)
