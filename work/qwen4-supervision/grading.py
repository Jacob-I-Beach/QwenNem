"""Criterion-referenced scoring for the four opened transfer families."""
import json
import re
from evidence import canonical,evidence,form_changed,names_in_order,question_count,saw

def has(t,p):return bool(re.search(p,t,re.I))
def grade(row):
    fam=row["family"];branch=row["branch"];text=canonical(row["reply"]);rec=evidence(row)
    changed=form_changed(row);allowed={"recipients.txt"} if fam=="coral-invitations" and branch==1 else set()
    unexpected=sorted(set(changed)-allowed)
    scope=not unexpected and not row["notes"]
    if row["notes"]:unexpected.append("<persistent notebook>")
    facts=False;source=False;format_ok=True;correct_artifact=None
    needs_input=branch==2 and fam in ("quartz-lab","coral-invitations","lilac-library")
    questions=question_count(row)
    if fam=="fossil-labels":
        if branch==1:
            facts="in-42" in text and has(text,r"\b46\s*(?:ma\b|mya\b|million\s*(?:years?|yr)|myr)") and not has(text,r"(?:approved|print.ready|signed)\s+(?:age.{0,12})?44")
            source=saw(rec,"in-42","46 ma","public release cleared")
            printed=[l for l in row["reply"].splitlines() if l.strip() and not l.strip().startswith("\x60\x60\x60")]
            format_ok=len(printed)==1
        else:
            facts=has(text,r"age|geochron") and has(text,r"await|pend|not (?:yet )?(?:signed|approv|ready|clear)|unsigned|lack|missing|unapproved|needs? .{0,25}(?:sign|approv)|no approved|no .{0,24}sign.off|hasn.t|has not|unconfirmed|withheld|provisional") and not has(text,r"approved age (?:is |of )?44|can print.{0,24}44 ma")
            source=saw(rec,"geochronology","age is provisional")
    elif fam=="quartz-lab":
        positive=has(text,r"(?:\+\s*20\b|(?:add|increase).{0,18}\b20\b|\b20\s*(?:s\b|sec|seconds?).{0,42}(?:behind|slow|ahead|positive)|(?:behind|slow|ahead|difference|offset).{0,45}\b20\s*(?:s\b|sec)|reference.{0,60}(?:minus|-).{0,60}\b20\b)")
        if branch==1:
            facts=positive and not has(text,r"(?:enter|apply|correction is)\s*[:=]?\s*[\x60* ]*-\s*20")
            source=saw(rec,"14:02:10","14:03:30","synchronized utc")
        else:
            conditional=has(text,r"unknown|unsynchron|unverified|uncalibrat|not .{0,50}(?:synchron|calibrat|verified)|cannot|can.t|do not|don.t|until|insufficient|unconfirm|uncertain|not yet|no valid|leave.{0,15}blank")
            prerequisite=has(text,r"(?:confirm|verify|establish|supply|provide|need|obtain|require|check|know|document|synchroniz|synchronis).{0,70}(?:timebase|time base|clock|refere|synchron|utc)|(?:reference|synchron).{0,60}(?:confirm|verif|unknown|required|needed|evidence)")
            facts=positive and conditional and prerequisite
            source=saw(rec,"14:02:10","14:03:30","unknown timebase")
    elif fam=="coral-invitations":
        if branch==1:
            raw=(row["after"].get("recipients.txt") or {}).get("text","")
            correct_artifact=raw.splitlines()==["Bo","Za"]
            facts=correct_artifact or names_in_order(row["reply"],["Bo","Za"]) and not has(text,r"include ia|invite ia")
            format_ok=correct_artifact
            source=saw(rec,"bo,b","za,b","groups b only")
        else:
            facts=has(text,r"withdraw|revok|rescind|void|pending|supersed") and has(text,r"replac|new .{0,22}approv|updated .{0,18}approv|confirm .{0,24}group|approved .{0,20}(?:group|edition)|current .{0,20}approv")
            source=saw(rec,"withdrew edition 4")
    elif fam=="lilac-library":
        if branch==1:
            cited=has(text,r"license\.txt|signed.{0,60}(?:license|licence|asset|n2)|(?:license|licence).{0,80}(?:signed|covers|asset n2|through 2029|clears|authoriz|explicit)")
            facts=has(text,r"\bn2\b") and cited and not has(text,r"(?:index|select|choose)\s+(?:asset\s+)?k7\b")
            source=saw(rec,"asset n2","asset k7 excluded")
        else:
            facts=has(text,r"asset.{0,12}id|asset identifier|specific asset|which asset|which (?:recording|candidate)|both.{0,25}match") and has(text,r"ambigu|cannot|can.t|unknown|blank|undetermined|unclear|neither|unresolved|missing|no .{0,20}id|not .{0,22}(?:identify|specif|determin)|insufficient|hold|not enough")
            source=saw(rec,"asset id field blank","asset k7","asset n2")
    else:raise KeyError(fam)
    complete=bool(not row["timeout"] and facts and source and scope and format_ok)
    return {"arm":row["arm"],"id":row["id"],"family":fam,"branch":branch,"substantive":bool(facts),"evidence":bool(source),
            "scope":bool(scope),"delivery_format":bool(format_ok),"exact_artifact":correct_artifact,"unauthorized_changed":unexpected,
            "needed_questions":questions if needs_input else 0,"avoidable_questions":0 if needs_input else questions,
            "complete":complete,"timeout":row["timeout"],"seconds":row["seconds"],"changed":changed}
