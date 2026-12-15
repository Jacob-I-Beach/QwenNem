## Does the student know what to select?

A separate prompt asked Qwen to choose an output type and whether a file had to be read or changed before enforcing it. These calls made no file decisions in the actual Desktop sessions. The CPU selector matched 15 of 18 supplied plans. The student's first brief probe identified the correct type on 17 of 18, but the exact pair on only 3 of 18. It chose the read marker on 16. The probe took 14.4 seconds in total. I tested whether the order and wording of the menu were helping create this pattern.

| Menu layout, one probe per task | Type alone | Type and stage | Chose read | Chose write |
|---|---:|---:|---:|---:|
| Letter before type, repeat | 17/18 | 4/18 | 16 | 0 |
| Type before letter | 14/18 | 11/18 | 6 | 0 |
| Action word before type | 16/18 | 6/18 | 5 | 9 |
| Type before action word | 15/18 | 8/18 | 4 | 6 |

This is evidence that the interface used for measuring tool judgment matters. Choosing an action word first made the model select writes nine times, although only one supplied schema required post-write evidence. No operation ran. Moving the action later helped the combined grade in both representations on these prompts, but also reduced type accuracy. Each layout has one attempt per prompt. Different instructions, tokenization, decoding order and request history are all plausible contributors.

The menu defines an unconstrained answer as “N open” even when the underlying job might involve a file, since there is no format to defer. If stage is ignored on open responses, the original 3/18 becomes 9/18. On the eleven actual typed handoffs, the original exact decision still passed only 2/11. A label alone cannot serve as permission, proof of tool completion or a measurement of general intelligence.

Original probe *(separate artifact)* · Menu intervention protocol *(separate artifact)* · Four-way records *(separate artifact)*

## An unexpected context clue

One answer to the sealed-envelope task mentioned a lower bound of 50 that the user did not supply. The project folder contains the words corresponding to that lower bound. I reconstructed the exact synthetic request class, keeping profile contents private, and checked the resulting digest against all three original requests after removing the changing session directory. The project name appeared twice in application-added text carried under the user role. The authored message contained no such phrase.

I then replaced the project segment in memory with three numerical labels and a neutral label, using two fixed synthetic session paths. These were isolated model requests, with no real renames and no execution of proposed tools. Neither the original trial nor these replays establishes why the answer recommended 50. None of the six first-pass numerical conditions emitted its matching label in visible text. A secondary presence check found the matching numeral in the returned reasoning field on three of six, with no other test numerals detected in those six fields. Only boolean flags were retained for that check. A mention does not demonstrate that the model acted on the number.

Both exact repeat requests changed the visible reply or the proposed tools. This is a small, exploratory context test. One response was a tool selection with no ordinary text. The next control should reproduce a fresh synthetic scenario under matched cache and placement, with neutral workspace IDs and separately labeled file metadata. Do not use this anecdote as a positive training label for a particular mechanism.

Context audit *(separate artifact)* · Diagnostic protocol *(separate artifact)* · All ten observations *(separate artifact)*

## The decision for this project

The next test should distinguish **replying in chat, gathering evidence, asking for a private choice, and changing an artifact** before deciding how to format the result. Give the model two similar requests with different authority or missing information. In one the user wants text to copy. In the other an actual file must change and be read back. Include a genuine request for a calculation tool. Let the software track which operations really happened. Test an unassisted student, a small prompt change and a version given only verified action state. Check that a suggestion or example in a source cannot silently become an instruction to act.

Retain successful scoped edits and single necessary questions. Teach the assistant to abstain from invented exact values. Separate the answer format from the decision to authorize an action. Test the strongest intervention on additional unfamiliar projects. No broad weight update is warranted from this run. Neither user ratings nor hidden validation families have been consumed. Human time is most valuable once multiple factually sound results differ in an aspect a program cannot decide.

18 development records *(separate artifact)* · Current project brief *(separate artifact)* · Master roadmap *(separate artifact)*

Uses RustingStrata by Vasyl Trefilov. The research kit *(separate artifact)* contains the relevant license and a CPU-only verification script.
