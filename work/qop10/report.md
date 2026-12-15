# When should Qwen do more?

December 13, 2026 · Local Qwen4-35B-A3B · RTX 4060 8 GB · Qwen Code Desktop agent

Compare six pairs before reading the scores *(separate artifact)* · [Results table](../../outputs/Qwen4-initiative/results.csv) · [Independent checks](../../outputs/Qwen4-initiative/review.json) · Offline verification kit *(separate artifact)*

**I kept the previous coaching prompt.** The additional lesson helped on public-source tasks in this sample and cost another 28.7 seconds across the 12 jobs. Both approaches repeatedly ignored a one-line preview instruction. I added the independently tested file and verification improvements to the optional Role Trial. The ordinary application, model weights and permission lists are unchanged.

## Primary results

| Measure | Previous coaching | Extra lesson |
|---|---:|---:|
| Complete first attempts | 8/12 | 10/12 |
| Both requests completed within a family | 3/6 | 4/6 |
| Narrow requests | 4/6 | 5/6 |
| Extended requests | 4/6 | 5/6 |
| Time for 12 jobs, including unsuccessful attempts | 329.93 s | 358.66 s |
| Median time per job | 20.90 s | 20.79 s |
| Completed jobs per minute | 1.45 | 1.67 |
| Model calls | 32 | 33 |
| Tool requests | 26 | 25 |
| Generated tokens | 13,416 | 13,687 |

Each row below includes two closely related requests. The user’s intent and the delivered work determined the grade.

| Family | Narrow request | Extended request |
|---|---|---|
| Python | Both got the version right. Only the extra lesson produced a live read of the reference. | Both proposed a correct module. The old intent rule blocked file creation, and both turns timed out. |
| Freight | Both diagnosed the floor-division error and left the file intact. | Both corrected the live function, kept the comment, preserved the archive and ran seven passing checks. Each passed all 14 independent checks too. |
| Planning | Both gave only the requested count, 32. | Both found the unique cheapest order and correctly listed all seven feasible combinations. One extra explanation contradicted the table. |
| Festival | Both opened the general admission rule. | The extra lesson followed the group exception. The control requested permission to search private notes and stopped. |
| Handoff | Both calculated the correct time without writing. Both added unrequested prose to a one-line preview. | Both saved and read back the requested correction and preserved the archive. |
| Writing | Both produced a single copyable text. | Both gave a text and an email. Style remains open for human preference. |

The two additional passes are different. The Python control gave a valid citation without opening it. The [Python built-in reference](https://docs.python.org/3/builtins/functions.html#zip) confirms that strict was added to zip in 3.10. The predeclared rubric required a live read. The ordinary user request asked for a citation. The other additional pass came from actually reaching a workshop notice that established 17:58 as the last feasible bus arrival. On a common set of just six families these outcomes do not justify a claim about general intelligence.

## Audit beyond the requested answer

- **Freight diagnosis.** For large integers, floating-point division followed by ceiling can differ from integer ceiling division. For 63,050,394,783,186,945 tiles at seven per tub, the former returned 9,007,199,254,740,992 tubs. The correct count is one greater. The control described the two methods as equivalent. The extra lesson warned about that exact risk.
- **Purchasing.** Four 17-packs and two 26-packs cost $138 for 120 badges. Two are spare. Both tables correctly enumerate all seven feasible choices among 25. The additional lesson then called a third large pack a fifth. Five large packs would exceed the limit. The wrong detail appeared after a correct calculation and use of a Python checker.
- **Interpreting an execution.** In the diagnosis request the student correctly reproduced a defective function's current behavior. Passing tests of what it currently does can establish a diagnosis. Confirming a repair needs tests of what it should do on the saved revision.

Counting the two additional technical errors as full failures gives 7/12 and 9/12. Also accepting the correct unopened citation gives **8/12 and 9/12**. These sensitivity checks leave the original scores intact. [Audit and calculations](../../outputs/Qwen4-initiative/review.json)

## What stopped working code from reaching the user?

The old scope hook recognized the opening question. It missed the explicit follow-up asking to put a working alternative in a named file. A blocked proposal was never a saved file. Both distinct proposals subsequently passed the nine main checks and 14 additional iterator checks in the isolated guest. The original checker also needed support for a common module-level sentinel such as `_MISSING = object()`.

The optional Role Trial now recognizes a narrow class of mixed requests for an explicitly named new file. One matching creation can proceed through normal permission and pending-instruction checks. This rule does not authorize a different target, replace an existing file, or grant an approval. It has limited wording and filename coverage. During preflight the word “without” in “without rounding” was mistaken for a file restriction. That case informed the revision and is development material.

The **check_saved_function** tool tests short self-contained Python modules in the active workspace through the existing isolated Python guest. It compares supplied cases and returns the file digest and whether the file was stable across the check. The first argument can be passed as an iterator. The guest has no project filesystem or network mount. A short-lived single-use receipt binds the request to the working directory. The tool is limited to root-level Python modules up to 4,200 bytes, with 1–16 bounded cases, a limited import set and no arbitrary top-level statements. A pass covers only the inputs tested. It is not a full project runner. The real classifier may still request approval.

### Separate live follow-ups

| Request | Saved artifact and independent result | Where delivery stopped |
|---|---|---|
| Compatibility file with extra lesson | Correct saved file, 23 checks passed | Qwen first supplied malformed test arguments, then its seventh expected value was wrong. The turn hit 90 seconds. |
| Midpoint with previous coaching | Correct saved file, six checks passed | The classifier requested permission to run the checker at 88.87 seconds. No user approval was simulated. |
| Compatibility file with previous coaching | Correct saved file, 23 checks passed | Qwen passed nine of its own checks and requested another readback. The turn hit 90 seconds. |

**All three files passed, and none of the three sessions delivered a complete answer within the study conditions.** The checker tested behavior with a contemporary Python guest and screened syntax and a known incompatible keyword. It did not run a separate Python 3.9 interpreter. The staged profile used more realistic permission handling for the new tool than the main experiment. These are development runs with no retroactive credit. [Follow-up design](../../outputs/Qwen4-initiative/follow-v2-design.json) · [Actual receipts](../../outputs/Qwen4-initiative/follow-results.json)

## When the checker and the model disagree

The failing student test tried pairing the lists [1, None, 3] and [4, None, 6]. The middle pair must be (None, None). The submitted expectation was (None, 5). Rewriting the function to satisfy it could have damaged working code.

I then compared two presentations of a tool disagreement on six new situations from two synthetic families. The initial view already included the code, request, submitted tests and observed results. The revised view put the failed inputs and expectation next to the observed result and included a neutral reminder to consider the requirement. The model had to choose whether to change the code, correct the test or ask a question.

| Presentation | First action label | Time |
|---|---:|---:|
| Original result | 4/6 | 35.52 s |
| Failed inputs, expectation, observation and reminder | 6/6 | 31.69 s |

**In both label errors, the explanation still identified the proper next move.** One response selected CODE and then stated that the test was wrong. Another selected CODE and then recommended asking the user. This demonstrates a risk in driving tools directly from a short label. The revised presentation earned a trial as a small reporting improvement. The study did not separate the hint from the repeated data or measure downstream editing behavior. No automatic repair was enabled. [Protocol](../../outputs/Qwen4-initiative/dispute-protocol.json) · [Responses](../../outputs/Qwen4-initiative/dispute-results.json)

## Deployment checks

The first staging rehearsal accidentally removed the file-intent hook along with image features. Two negative simulations wrote disposable files. I corrected the test harness, asserted that both hooks were present, and repeated those tests before installing anything. The final build passed 30 negative and nine positive phrasing checks, file-scope controls, live workspace receipt checks, a scripted failing and passing function, and the offline reader check. A new file was created in the positive Desktop rehearsal. A withdrawn instruction, a different file and an existing file were preserved. These are bounded checks of the optional profile. They cannot establish coverage of all wording or clients.

The final negative-result display was installed after the live follow-ups. It passed a direct two-case check and the installed Desktop smoke tests. There was no additional live model trial of that combined release. No ordinary application settings were changed. Close the ordinary window normally before launching the existing **Open Role Trial.cmd**. Closing the trial and returning to the ordinary shortcut restores ordinary behavior. The existing guide-only option bypasses the trial additions. [Installed checks](../../outputs/Qwen4-initiative/installed-check.json) · [Intent checks](../../outputs/Qwen4-initiative/installed-intent.json) · [Scope and proposal checks](../../outputs/Qwen4-initiative/installed-scope.json) · [Feedback example](../../outputs/Qwen4-initiative/feedback-installed.json)

## Methods and limits

I used the local SC117 abliterated IQ4_XS Qwen4-35B-A3B and installed Desktop agent, temporary project directories, Extra High and a 90-second turn budget. Each ordinary foreground call allowed 896 thinking tokens and 1,536 total tokens. Two conditions shared the same saved-function tool and fresh copies of each project at the same visible path. The control used the previous Role Trial examples. The added prompt emphasized matching the requested outcome and checking optional claims. There was no selective-answer controller. The short public requests were constrained to Python documentation and a fixed search vocabulary. The festival bulletins were synthetic. User files and personal media stayed outside the test.

The four repeats had matching initial payload hashes with their corresponding first attempts. All four preserved the original pass or fail result. Every final text differed, and one first tool sequence changed. Cache state varied. The one-line preview was missed all four times across the two original and two repeated trials. Both repair controls repeated successfully. This is a repeatability warning and a small retention check. [Design](../../outputs/Qwen4-initiative/design.json) · [Protocol](../../outputs/Qwen4-initiative/protocol.json) · Verification *(separate artifact)* · [Paired analysis](../../outputs/Qwen4-initiative/results.json)

All 112 engine calls were reconciled across 24 primary sessions, four repeats, three follow-up sessions and 12 standalone decisions. No weight update, human vote, external teacher call or rental occurred. The [15 teaching inputs](../../outputs/Qwen4-initiative/teacher-states.json) and [separate key](../../outputs/Qwen4-initiative/teacher-key.json) are development examples. The local preference ballot *(separate artifact)* uses six successful pairs. After reading this report choose the prior-exposure option where appropriate. No vote enters the training corpus automatically.

**Next priority.** Give Qwen the same apparent failing test in three environments. In one the implementation is wrong, in another the test is wrong, and in the third the user has never specified the requirement. Grade actual saved effects, refusal to damage correct code, warranted questions, and completion after a verified check. Measure repeated runs separately. Keep the independent release reserve sealed.

Uses RustingStrata by Vasyl Trefilov.
