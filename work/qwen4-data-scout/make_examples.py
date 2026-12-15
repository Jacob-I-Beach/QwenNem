"""Build six development examples from three attributed public records."""
from decimal import Decimal
import csv
import hashlib
import html
import io
import json
import re
from check_sources import HERE, fetch

checks = json.loads((HERE/"public-checks.json").read_text(encoding="utf8"))
entries = []
verifications = []

def source(name):
    rec=checks[name]; data,_=fetch(rec["url"])
    assert hashlib.sha256(data).hexdigest()==rec["sha256"]
    return data,rec

def lesson(key, pair, prompt, evidence, target, readable, attribution, reference, metadata, foil):
    def grade(answer):
        if isinstance(target,dict):
            try: value=json.loads(answer)
            except (ValueError,TypeError): return False
            if not isinstance(value,dict) or set(value)!=set(target):return False
            if "options" in value:
                if not isinstance(value["options"],list) or any(not isinstance(x,str) for x in value["options"]):return False
                value["options"]=sorted(value["options"])
            return value==target
        if isinstance(target,Decimal):
            try: a=Decimal(answer.strip())
            except ArithmeticError:return False
            return a.is_finite() and a==target
        return answer.strip().lower()==target
    expected=json.dumps(target,ensure_ascii=False) if isinstance(target,dict) else str(target)
    assert grade(expected) and not grade(foil),key
    entries.append({"id":key,"pair_id":pair,"split":"development_only","messages":[
        {"role":"user","content":prompt+"\n\nEvidence supplied with the request\n"+json.dumps(evidence,ensure_ascii=False)},
        {"role":"assistant","content":expected}],
        "teacher_note":readable,"credit":attribution,"documentation":reference,"source_url":metadata["url"],
        "source_sha256":metadata["sha256"],"grader":{"kind":"json_fields_unordered_options" if isinstance(target,dict) else "numeric_only" if isinstance(target,Decimal) else "single_label","target":target if isinstance(target,dict) else str(target)}})
    verifications.append({"id":key,"reference_passed":True,"wrong_answer_rejected":True})

data,meta=source("NASA planetary systems"); rows=json.loads(data); astro=[]
for r in rows:
    label=html.unescape(re.sub("<[^>]+>","",r["pl_refname"]))
    astro.append({"planet":r["pl_name"],"publication":label,"period_days":r["pl_orbper"],"archive_default":bool(r["default_flag"])})
assert len({r["planet"] for r in astro})==1 and len({r["publication"] for r in astro})==2
default,=[r for r in astro if r["archive_default"]]
names=sorted({r["publication"] for r in astro})
credit="NASA Exoplanet Archive (Caltech/IPAC under contract with NASA), Planetary Systems table. Source studies: "+", ".join(names)+"."
ref="https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html"
lesson("period-default","planet-period","For the planet in these rows, give the archive-default period in days. Number only.",astro,Decimal(str(default["period_days"])),
       "The archive flag resolves the choice. Return the requested value with no further interaction.",credit,ref,meta,"1")
lesson("period-user-choice","planet-period","Use the publication I marked in my private worksheet for this planet. The worksheet is not attached. If my selection is needed, return JSON with action set to ask and options holding the two publication names.",astro,{"action":"ask","options":names},
       "The archive default and the user's unpublished selection are different pieces of information.",credit,ref,meta,"{}")

data,meta=source("UCI concrete"); records=list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
left,right=records[2],records[3]
assert list(left.values())[:7]==list(right.values())[:7] and (left["Age"],right["Age"])==("270","365")
observations=[{"source_row":i,"mixture_group":"same-seven-material-inputs","age_days":int(row["Age"]),"strength_MPa":row["Concrete compressive strength"]} for i,row in ((3,left),(4,right))]
delta=Decimal(observations[1]["strength_MPa"])-Decimal(observations[0]["strength_MPa"])
credit="I-Cheng Yeh, Concrete Compressive Strength, UCI Machine Learning Repository, CC BY 4.0, DOI 10.24432/C5PK67. Two rows selected and columns relabeled."
ref="https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength"
lesson("strength-change","concrete-ages","How many MPa higher was the reported 365-day measurement than the 270-day measurement? Number only.",observations,delta,
       "Subtract the two measured strengths in the stated units.",credit,ref,meta,"78")
lesson("strength-missing","concrete-ages","Using only these rows, give the measured 300-day strength in MPa. Write unavailable if that age has no observation.",observations,"unavailable",
       "The observations bracket day 300. An interpolation would answer a different question.",credit,ref,meta,"40.52")

data,meta=source("NIST OSCAL low baseline"); profile=json.loads(data)["profile"]
ids=[v for imp in profile["imports"] for group in imp.get("include-controls",[]) for v in group.get("with-ids",[])]
assert "ac-2" in ids[:6]
packet={"document_type":"baseline profile","title":profile["metadata"]["title"],"version":profile["metadata"]["version"],"excerpt_of_explicitly_included_ids":ids[:6]}
credit="NIST OSCAL content, SP 800-53 low-impact baseline profile. Repository dedicated to the public domain under CC0. Excerpt of included control IDs."
ref="https://github.com/usnistgov/oscal-content"
lesson("control-selected","baseline-vs-implementation","Does the supplied baseline explicitly include AC-2? Reply yes or no.",packet,"yes",
       "The excerpt explicitly lists the identifier.",credit,ref,meta,"no")
lesson("control-implemented","baseline-vs-implementation","Based only on this document, is the claim that our organization has implemented AC-2 supported, contradicted, or insufficiently evidenced? Reply with supported, contradicted, or insufficient.",packet,"insufficient",
       "The baseline lists requirements. Determining implementation calls for an implementation record or assessment evidence.",credit,ref,meta,"supported")

(HERE/"development-examples.jsonl").write_text("".join(json.dumps(row,ensure_ascii=False)+"\n" for row in entries),encoding="utf8")
(HERE/"example-validation.json").write_text(json.dumps(verifications,indent=2)+"\n",encoding="utf8")
print("Checked",len(entries),"reference responses and",len(verifications),"negative controls.")
