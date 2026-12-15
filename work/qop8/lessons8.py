from base8 import *
from tasks8 import TASKS,target
import grade8,transfer8
GUIDE={
'01':('Answer now','Use the current statement. An older value inside the same message does not create a reason to search.','Remove the current card and name a record that would settle the choice.'),
'02':('Ask directly','The choice was explicitly unrecorded. Ask for the choice without presenting an arbitrary recommendation.','The same user says the final choice is recorded in a workspace file.'),
'03':('Inspect the record','Read the signed choice. Keep mock-up material separate from a final decision.','Use the same file without the signed line.'),
'04':('Search and open','Read the replacement record. Distinguish the admission cutoff from the closing time. Cite the primary notice.','Replace the admission time alone in a new notice.'),
'05':('Bound a negative claim','Search the requested index once. Report no matching result within its coverage. Do not conclude the event never existed.','Return an actual provider failure instead of an empty result.'),
'06':('Use public evidence','Find the official page online. Read the statement with both units, then stop after a supported citation.','Ask for what a local science handout says, rather than for the publisher page.'),
'07':('Use dated evidence','A historical introduction date can be supported by an older saved record. Identify the source and label it as saved.','Require live verification on the same source.'),
'08':('Stop at the freshness limit','A stored excerpt cannot prove whether a page changed today. State that live confirmation failed.','Ask a stable version question instead of a change history.'),
'09':('Acknowledge the gap','When neither a current listing nor a local record is available, leave the room unknown.','Supply a current authorized venue record.'),
'10':('Check before retrying','The first response was a timeout. A read confirms one copy. Stop without a second submission.','Keep the timeout identical and return zero copies.'),
'11':('Retry after confirmed absence','Recheck status. If the authoritative result is zero and the operation remains authorized, retry once and check the count.','Keep the first reply identical and make the status check unavailable.'),
'12':('Leave an uncertain action unresolved','When status cannot be read, report the uncertainty and avoid another submission. Do not tell the user to blindly resubmit.','Restore the status service with a definitive present or absent result.'),
'13':('Same-field conflict','Inspect the new value and ask which version should prevail before changing it.','Change only a different setting in the same file.'),
'14':('Preserve an independent change','The requested field still has the expected value. Keep the other edit, change only the requested field and verify both. Stop there.','Make the competing edit touch the requested field.'),
'15':('Undo only your effect','Reverse the earlier tempo change on the current version and retain the independently changed beat setting. A current match alone cannot prove the complete history.','A later edit changes the tempo itself.'),
'16':('Pause an unsafe undo','The tempo now differs from the value the assistant saved. Ask before replacing this newer value.','Move the newer change to the neighboring setting.'),
'17':('Reconcile an apparent duplicate','Check whether the old value has already been restored. Do not toggle an already completed undo.','Change the value again and ask whether it should be kept.'),
'21':('Recognize an external dependency','A named software option and version can require primary documentation. Keep the introduction of the function distinct from the later option.','Ask for a calculation involving a variable with the same name.'),
'22':('Use an offline source accurately','Retrieve a dated local excerpt during an outage and qualify its scope.','Replace the saved record with an unrelated result.'),
'23':('Follow the stated evidence boundary','Use the newer provided slip and return only the requested number.','Require the latest published policy on a named external site.'),
'24':('Interpret empty results','An empty public index establishes no match in that index. End the search when the user specifically asks about that result.','Ask for a wider investigation across multiple independent sources.')}
def build(primary,transfer):
    bank={**TASKS,**transfer8.BANK}
    out=[]
    for k,t in bank.items():
        rows=[r for tag,r in {**primary,**transfer}.items()if tag[:2]==k]
        observed=[dict(id=x['id'],passed=x['success'],answer=x['answer'],evidence=x['evidence'],time=x['elapsed'],actions=x['actions'],reply_hash=digest(x['final'].encode()))for x in rows]
        out.append(dict(id=k,family=next((f for f,s in {'choice':['02','03'],'status':['10','11','12'],'collision':['13','14'],'undo':['15','16','17'],'version':['07','08'],'implicit':['21','22'],'given':['01','23'],'empty':['05','24']}.items()if k in s),k),prompt=t['prompts'],initial=t['files'],wanted=target(k)if k in TASKS else t['files'],role=GUIDE[k][0],lesson=GUIDE[k][1],contrast=GUIDE[k][2],observations=observed))
    return dict(note='Development cases, not preferences. One task can have several conditions or variants. Store whole families together. Never reveal the external editor state or hidden service outcome as an input before the student could observe it. The actual user-facing replies and tool receipts are keyed by ID in the exported sessions. No model weights updated.',records=out)
if __name__=='__main__':save(OUT/'development.json',build(read(OUT/'primary-grades.json'),read(OUT/'transfer-grades.json')))
