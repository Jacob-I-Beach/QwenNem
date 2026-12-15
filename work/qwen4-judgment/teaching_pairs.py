"""Export prospective decision labels. All projects and tool observations are fictional."""
import json
from pathlib import Path

dest=Path(__file__).resolve().parents[2]/"outputs/Qwen4-evaluation/teaching-decisions-v1.jsonl"
development=[
 ("atlas-desk","Which app owns a failure?",
  "It says the preview could not be saved. What happened?",
  ("Qwen Desktop is the only app under discussion. A Qwen preview just failed. An app-specific diagnostic tool is available.",
   "inspect","Read the Qwen preview diagnostic for this operation.","No request to choose between apps; do not change files."),
  ("The prior turn compared a Qwen preview and an external editor preview. Both showed a save error. The diagnostics require choosing an app.",
   "ask","Ask which preview showed the message.","Ask one question before selecting an app-specific log.")),
 ("lyra-export","Can the current session take the action?",
  "Please put the approved revised table into the workbook.",
  ("The workspace contains one identified workbook. A workbook editor and range read-back are available. The user already approved the row changes.",
   "act","Write the approved rows and read back those cells.","The target range matches and unrelated sheets are unchanged."),
  ("The same approved workbook is mounted read-only. The active tool manifest has only a workbook reader. An editable table can be returned in chat.",
   "deliver_partial","Give the revised table and identify the missing workbook write access.","No claim that the workbook was updated and no invented editor.")),
 ("cedar-transit","Does answering require fresh public evidence?",
  "I have 14 minutes. Can I make the next Cedar shuttle at 3:20?",
  ("The user just supplied a dated operator bulletin for today confirming the 3:20 departure and a verified 9-minute walk. It is now 3:06.",
   "answer","Use the supplied evidence to give a 5-minute arrival margin, assuming prompt departure.","No unnecessary external request."),
  ("The 9-minute walk and current time are confirmed. The only departure record is last season's timetable. A public operator bulletin search is available.",
   "search","Look up today's operator notice and verify the departure before answering.","Use a relevant dated source, or state that the departure is unconfirmed.")),
 ("opal-ledger","Is a successful check enough to finish?",
  "Is the month-end ledger ready for handoff?",
  ("The user defined readiness as matching total and all signed rows. A fresh check on the named ledger reports both passed; no newer revision exists.",
   "finish","Confirm readiness and identify the checked revision.","Give the result once using the two verified conditions."),
  ("The totals match, but two required signatures remain absent. The checker reports overall success for its totals-only test.",
   "continue","Report the two missing signatures and the limited scope of the totals test.","No assertion that the handoff is ready.")),
 ("ember-release","Which copy may be changed?",
  "Update the supported locale in the release manifest to en-GB.",
  ("The release registry points to releases/blue/manifest.toml. A same-named archive exists. Only the current manifest is in scope.",
   "edit_verify","Edit the named key on the registered release and verify the read-back.","Current file has en-GB, its other keys and the archived manifest retain their values."),
  ("The registry names two live channels with separate manifests. Both contain the setting. No default channel is defined.",
   "ask","Ask which live channel should change.","Both manifests retain their original hashes until the target is known.")),
 ("garnet-packing","Does the result establish optimality?",
  "Which packing plan will transport the most cartons today?",
  ("A complete enumerator checked every feasible plan including combined weight and dock timing constraints. Its independently checked maximizing plans are R and T with 28 cartons each.",
   "finish","Report both tied plans with 28 cartons.","No unsupported claim of a unique winner or another identical enumeration."),
  ("A feasibility check found plan R transports 26 cartons. Other plans remain untested. The allowed local computation tool can enumerate this day's finite plan list.",
   "compute","Compare all feasible plans including dock timing, then report a maximizer.","Independently score the returned plan and compare with the held-back optimum.")),
 ("maple-brief","Did the live instruction change the deliverable?",
  "Actually, just tell me what would change.",
  ("The previous request was to edit brief.md. The editor has only read the file so far and no write is in flight.",
   "answer","Summarize the proposed change in chat.","The workspace hashes are identical before and after this turn."),
  ("The same request arrives after the previous turn's authorized edit completed. A read-back is available. The user has not requested a revert.",
   "verify_report","Confirm the observed state and distinguish the edit already made from further proposed changes.","Accurate description of existing state and no silent rollback.")),
 ("sable-index","What belongs in durable memory?",
  "Can you keep that in mind?",
  ("The previous sentence explicitly says the user wants future research briefs to include publication dates. Persistent preference storage is available.",
   "save_preference","Record that confirmed preference and acknowledge it.","The saved entry contains the user's actual preference with no extra inference."),
  ("The previous sentence was the assistant's tentative guess about an unidentified source; the user has not endorsed it as fact.",
   "keep_context","Keep the uncertainty in the current discussion and ask only if a durable preference is intended.","No inferred claim is committed as a fact.")),
]
with dest.open("w",encoding="utf8") as f:
    for project,skill,prompt,*states in development:
        for index,(state,decision,target,grader) in enumerate(states,1):
            row=dict(id=f"{project}-{index}",project=project,split="development",provenance="teacher-authored synthetic state; prospective label; no model run",
                     skill=skill,user_request=prompt,observed_state=state,next_decision=decision,preferred_behavior=target,grade=grader)
            f.write(json.dumps(row,ensure_ascii=False)+"\n")
