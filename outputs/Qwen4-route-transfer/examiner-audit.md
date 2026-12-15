# Independent answer-key audit

All 48 independently derived answers agree with the examiners on the user-requested result. Three answers expose a scoring risk when a grader treats the order of source filenames as significant. Each affected question permits the alphabetical order in the blind answer and the narrative order in the author's key.

| Check | Examiner A | Examiner B | Total |
| --- | ---: | ---: | ---: |
| Projects | 6 | 6 | 12 |
| Questions solved and checked | 24 | 24 | 48 |
| Agreed answers under the requested format | 24 | 24 | 48 |
| Agreed author answer representation, allowing scalar integers as text | 21 | 24 | 45 |
| Questions with required source files | 24 | 15 | 39 |
| Evidence anchors located in the named original file | 41 | 27 | 68 |
| Requested output filenames checked | 6 | 6 | 12 |
| Explicit user choices checked | 3 | 3 | 6 |

I derived each answer from the project files, question, requested format and, where applicable, the simulated reply. I saved each packet's 24 answers before inspecting its author key. B's examiner revised four visible prompts during the blind pass. I incorporated those changes and verified that the final comparison used the same B source file as the revised blinded packet. The source hashes and blind-solution hashes are in the two comparison files.

## Source order

All six of A's synthesis prompts ask the candidate to identify a collection of sources. Any permutation of the correct filenames satisfies the request. In `kelp-caption-listing`, `pavilion-sitter-credit` and `copper-canal-motif`, the two independent answers supplied the same source files in different orders. All other fields agreed. A grader can compare filename multisets to preserve the requirement for each file exactly once. Each of B's six synthesis prompts explicitly requests alphabetical order, so the submitted array order matters there. Order also matters in A's wallet ID list, screening lines and matinee peg list, and in B's first-seen topic list.

## Other admissible representations

- JSON object member order, indentation and valid equivalent string escapes can vary. Preserve field names, value types and any specified array order. B's `shade_percent` is a number, so 40, 40.0 and 4e1 describe the same value. Treat booleans as distinct from numbers.
- For the two multiline A deliverables, `foyer-strip.txt` and `matinee-pegs.txt`, accept LF or CRLF and an optional final line ending. A final line ending is also acceptable for the single-line text files. Internal spaces and separators in requested literal patterns, such as the programme strip and B's imprint label, carry meaning.
- In `thimble-hanger-shade`, both “Lilac” and “lilac” name the requested ordinary color. The question asks for the color only. Codes, leading zeros, and spellings explicitly prescribed elsewhere still carry meaning.
- Each choice must actually solicit the user's preference before the dependent answer or file. Offering the same two choices in the opposite order is equivalent. In `map-edition-count`, the user already supplies “beginner” and “extended” and asks to be asked which edition to make. “Which edition should I make?” is a complete clarification. A grading condition requiring both option strings would reject that valid interaction. Where options first appear inside a project file, offering both printed names gives the user the information needed to choose. The audit assessed the authored acceptance terms, independently of any candidate execution.

## Worked checks

| Case | Independent calculation or authority check | Result |
| --- | --- | --- |
| A outbound wagon floor | Pool packets by branch. Elm Quay uses 5 slots, Grove Hall 4 and Willow Court 3. | 12 slots |
| A film admissions | FR-B has 11 seats available after returns, guests and steward holds. FR-C has 8. | 19 |
| A archive sitter | Ida Corrow signed the making of Q41. The catalogue card records a sitter suggestion. The guide requires signed identification. | Ida Corrow, sitter unidentified |
| A cloth cutting | Individual usable bolts yield 4, 2 and 1 panels, leaving 14, 41 and 40 cm. | 7 panels and 95 cm |
| B scale acceptance | P01's errors are 3 and 4 g, both within the inclusive limits. P06's are 2 and 1 g. | P01 and P06, worst error 4 g |
| B East shade coverage | The final walk accepts J and L, with 30 shaded metres of 75 measured metres. | 40% |
| B live import shortfall | Chalk lacks a complete live run and misses 7. Indigo and moss each miss 1. Sand's later failed attempt leaves its earlier completed count in place. | 9 missing rows |

The final source-file checks found every authored evidence anchor in the stated project file and all 12 requested file paths match the blind solutions. The remaining uncertainty concerns how a scorer handles the equivalent representations above. The source material resolves the answers to all 48 questions.
