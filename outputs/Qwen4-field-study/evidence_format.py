"""Turn an unambiguous five-source handoff answer into one machine-readable object."""
import argparse
import json
from pathlib import Path
import re


ROLES=("intake","approval","inventory","public_name","personnel")
FIELDS={"approval","counter","kits","releaser","source_ids"}
RECORD=re.compile(r"^\[([A-Z]{2}-\d{5,6})\]",re.M)


def complete_objects(text,titles):
    decoder=json.JSONDecoder();found=[];position=0
    while position<len(text):
        i=text.find("{",position)
        if i<0:break
        try:value,length=decoder.raw_decode(text[i:])
        except ValueError:position=i+1;continue
        if isinstance(value,dict) and set(value)==set(titles):
            found.append(value);position=i+length
        else:position=i+1
    return found


def source_shape(value):
    if isinstance(value,list):
        if len(value)!=5 or not all(isinstance(i,str) for i in value):raise ValueError("Expected five source IDs.")
        ids=[s.strip().upper() for s in value];mapping=None
    elif isinstance(value,dict):
        mapping={}
        for role,item in value.items():
            if not isinstance(role,str) or not isinstance(item,str):raise ValueError("Invalid source mapping.")
            role=re.sub(r"[\s_-]+","_",role.strip().lower())
            if role in mapping:raise ValueError("Duplicate source role.")
            mapping[role]=item.strip().upper()
        if set(mapping)!=set(ROLES):raise ValueError("The source map must identify each evidence role.")
        ids=[mapping[k] for k in ROLES]
    else:raise ValueError("Expected a list of five sources or a map of their five roles.")
    if len(set(ids))!=5:raise ValueError("Repeated source record.")
    return ids,mapping


def render(text,archive,titles):
    known=set(RECORD.findall(archive));objects=complete_objects(text,titles)
    distinct={json.dumps(obj,sort_keys=True,ensure_ascii=False):obj for obj in objects}
    if len(distinct)!=1:raise ValueError("Expected one unambiguous complete answer.")
    obj=next(iter(distinct.values()))
    for title,row in obj.items():
        if not isinstance(row,dict) or set(row)!=FIELDS:raise ValueError("Invalid fields for "+title)
        if type(row["kits"]) is not int or row["kits"]<0 or not isinstance(row["counter"],str) or not row["counter"].strip():
            raise ValueError("Invalid kit count or counter.")
        if not (isinstance(row["releaser"],str) or row["releaser"] is None):raise ValueError("Invalid releaser.")
        ids,mapping=source_shape(row["source_ids"])
        if not set(ids)<=known or row["approval"] not in ids:raise ValueError("A cited record is absent or approval is unsupported.")
        if mapping and mapping["approval"]!=row["approval"]:raise ValueError("Approval and its citation disagree.")
        # Preserve supplied role assignments. Formatting must not disguise a swapped pair.
        row["source_ids"]=mapping if mapping else ids
    return obj


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("reply",type=Path);p.add_argument("archive",type=Path)
    p.add_argument("title",nargs="+");a=p.parse_args()
    try:obj=render(a.reply.read_text(encoding="utf8"),a.archive.read_text(encoding="utf8"),a.title)
    except ValueError as e:p.exit(2,str(e)+"\n")
    print(json.dumps(obj,ensure_ascii=False,indent=2))
