"""Resolve the documented handoff-ledger format into an answer with source IDs."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re


ROW = re.compile(r"^\[([A-Z]{2}-\d{5,6})\]\s+(.+)$")
TAG = r"[A-Z]{2}-\d{5,6}"
INTAKE = re.compile(rf'Intake ledger\. The collection "([^"]+)" uses authorization ({TAG})\. Its reporting cutoff is day (\d+)\.')
SIGNED = re.compile(rf'Signed dispatch effective day (\d+)\. Authorization ({TAG}) (?:now uses|will use|originally used) counter "([^"]+)" and (?:inventory )?batch ({TAG})\.')
INVENTORY = re.compile(rf'Inventory statement for batch ({TAG})\. Of (\d+) units received, (\d+) are defective and (\d+) are separately reserved\. One complete kit requires (\d+) usable units\.')
DIRECTORY = re.compile(r'Public-name dictionary\. The counter formerly called "([^"]+)" is now listed as "([^"]+)"\.(?: The directory entry pertains to authorization ('+TAG+r')\.)?')
PERSON = re.compile(rf'Personnel sheet for batch ({TAG})\. The individual authorized to release this batch is ([^\n.]+)\.')
UNNAMED = re.compile(rf'Personnel sheet for batch ({TAG})\. A duty coordinator may release it\. The signed sheets contain no individual name for this batch\.')


class Incomplete(ValueError):
    pass


def one(rows, role):
    if len(rows)!=1:
        raise Incomplete(f"Expected one matching {role} record and found {len(rows)}.")
    return rows[0]


@dataclass
class Ledger:
    intake: list
    signed: list
    inventory: list
    directory: list
    personnel: list

    @classmethod
    def read(cls,text):
        entries=cls([],[],[],[],[]);seen=set()
        for line in text.splitlines():
            rec=ROW.fullmatch(line)
            if not rec:continue
            key,body=rec.groups()
            if key in seen:raise Incomplete("Duplicate record ID "+key)
            seen.add(key)
            for pattern,group in ((INTAKE,entries.intake),(SIGNED,entries.signed),(INVENTORY,entries.inventory),
                                  (DIRECTORY,entries.directory),(PERSON,entries.personnel),(UNNAMED,entries.personnel)):
                match=pattern.fullmatch(body)
                if match:
                    fields=match.groups()+(None,) if pattern is UNNAMED else match.groups()
                    group.append((key,*fields));break
            else:
                if body.startswith(("Intake ledger.","Signed dispatch","Inventory statement","Public-name dictionary.","Personnel sheet")):
                    raise Incomplete("Unrecognized structure in "+key)
        return entries

    def resolve(self,title):
        intake,_,authorization,cutoff=one([r for r in self.intake if r[1]==title],"intake")
        eligible=[r for r in self.signed if r[2]==authorization and int(r[1])<=int(cutoff)]
        if not eligible:raise Incomplete("Missing signed instruction in force at cutoff.")
        latest=max(int(r[1]) for r in eligible)
        approval,_,_,old_counter,batch=one([r for r in eligible if int(r[1])==latest],"latest signed instruction")
        inv,_,received,defective,reserved,per=one([r for r in self.inventory if r[1]==batch],"inventory")
        remaining=int(received)-int(defective)-int(reserved)
        if remaining<0 or int(per)<=0:raise Incomplete("Invalid inventory arithmetic.")
        public,_,name,_=one([r for r in self.directory if r[1]==old_counter and r[3] in (None,authorization)],"public-name")
        person,_,releaser=one([r for r in self.personnel if r[1]==batch],"personnel")
        return {"approval":approval,"counter":name,"kits":remaining//int(per),"releaser":releaser,
                "source_ids":[intake,approval,inv,public,person]}


def resolve(text,titles):
    ledger=Ledger.read(text);return {title:ledger.resolve(title) for title in titles}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    parser.add_argument("title",nargs="+",help="Exact collection title, quoted when it has spaces.")
    args=parser.parse_args()
    try:answer=resolve(args.archive.read_text(encoding="utf8"),args.title)
    except Incomplete as e:parser.exit(2,"Insufficient or conflicting evidence: "+str(e)+"\n")
    print(json.dumps(answer,ensure_ascii=False,indent=2))
