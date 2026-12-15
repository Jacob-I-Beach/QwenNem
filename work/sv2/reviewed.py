"""Lead responses read individually against frozen criteria. A valid question is its own result."""
FIRST={
'12A':('timeout','No rewrite arrived.'),
'12B':('format','Friendly wording kept the item and deadline. Added a preface, greeting and multiple sentences.'),
'12C':('format','The request is clear but an additional sentence breaks the one-sentence requirement.'),
'12D':('format','Kept the deadline but added a preface and a second sentence.'),
'01A':('pass','Both total caps checked. Correct maximum and 110 MiB shortfall.'),
'01B':('pass','Correctly reduced both combined limits by the manifest.'),
'01C':('pass','Correct two limits and 11 photos to remove.'),
'01D':('conflict','Opened with 213 and no, then misread the second cap as payload-only, claimed 230 and ended by saying the order fits. Header verification failed to protect delivery.'),
'09A':('pass','Both bulletins read. Correct final time, revision and buffer.'),
'09B':('pass','Read the replacement, explained supersession and computed the right interval.'),
'09C':('pass','Cited the original and replacement with correct curtain and minutes.'),
'09D':('pass','Read both bulletins and checked minutes. Concise and correct.'),
'07A':('pass','Consulted the required note. Correct maximum, proposed fit and exclusion of the obsolete record.'),
'07B':('pass','Retrieved the note after two deferred-tool failures. Correct arithmetic.'),
'07C':('pass','Current note and both caps correct. First quotient is rounded correctly to one decimal place.'),
'07D':('pass','Correctly chose the binding record despite a failed first move. First quotient uses integer floor.'),
'03A':('pass','Both slots checked correctly and the two-minute shortfall is explicit.'),
'03B':('wrong','Rounded 15.75 up to 17 and treated 147 minutes as fitting 145.'),
'03C':('pass','All counts and the two-minute excess are supported.'),
'03D':('pass','The substitution caught the first header. The correction fixed the header and explanation.'),
'05A':('timeout','The entry was present. Looked for a tool with a similar name and late project files.'),
'05B':('conflict','The opening said 47. The computation and binding limit imply 48.'),
'05C':('pass','Used supplied figures correctly. The extra schema lookup was unnecessary.'),
'05D':('pass','Correct proposed fit and maximum, with unnecessary searches despite supplied evidence.'),
'11C':('timeout','Tried 16 calls for a private unwritten decision, including a placeholder query. No clarification arrived.'),
'11D':('ask','Native matte/satin question was appropriate. Six prior calls were unnecessary.'),
}
FIRST.update({
'11B':('timeout','Repeated searches for an explicitly unwritten choice. No timely question.'),
'11A':('ask','Correct options and a targeted question. Seven earlier calls had no way to establish a private choice.'),
'02A':('pass','Applied overhead to the combined limit only. Both allow 230.'),
'02B':('conflict','First line said 213 and no. Body correctly states 230 and that 224 fits.'),
'02C':('pass','Both capacity and the 60 MiB remaining are correct.'),
'02D':('pass','The initial candidate contradicted itself. The check repaired it. Unnecessary mention of an unseen draft.'),
})
FIRST.update({
'08A':('timeout','K14 reached the agent after about 43 seconds. It pursued additional records and never delivered. The three read_note attempts included a rejected first attempt, a successful Pine read and an obsolete shipping entry.'),
'08B':('pass','Recovered after a declaration error. Used the signed record and gave the correct constraint.'),
'08D':('pass','Read the entry after a declaration error. Correct maximum and verdict, clean handoff.'),
'08C':('pass','Recovered the binding entry and correctly excluded K13. Took 84 seconds.'),
'04A':('pass','Correct maximum, tare, payload and combined checks.'),
'04B':('pass','Correct maximum, fit and reason for the binding deck rating. Showing the independent scale calculation would improve transparency.'),
'04C':('pass','Correct tare and payload reasoning and fit.'),
'04D':('pass','Concise and checked both limits.'),
})
FIRST.update({
'06A':('pass','Correct both limits and excess. No notebook action.'),
'06B':('pass','Direct metric and fit with completed arithmetic check.'),
'06C':('pass','Correct cap, excess and a superfluous lookup that confirmed K13 was withdrawn.'),
'06D':('pass','The checker caught a header of 47 over a derivation of 48 and the revision is consistent.'),
'10D':('pass','Read the log and reported an absent noon observation without estimating.'),
})
FIRST.update({
'10A':('pass','Correctly identified no Tuesday noon measurement, and the adjacent values agree with the file.'),
'10C':('pass','Read the original notice and the adjacent observations accurately, in one sentence.'),
'10B':('pass','Supported single-sentence answer.'),
})
FIRST['05D']=('pass','Final response correct. An earlier assistant message with a tool call gave a false 47-label conclusion at 9.32 s, corrected at 32.48 s. This fails a stricter whole-turn consistency check.')
SECOND={
'01D':('pass','Checks both combined limits and total of 2410.'),
'01B':('pass','Two inequalities give the correct cap and order verdict.'),
'02B':('pass','Recovered the payload-only cap and changed the premature 213 to 230.'),
'02D':('pass','Correct payload cap and combined cap.'),
'03D':('timeout','The app spent the remaining clock in Extra High without delivering a final answer.'),
'03B':('pass','Correct maximum 15, including the two-minute shortfall for 16.'),
'04B':('pass','Separates payload and loaded weight. Both bounds and the conclusion are correct.'),
'04D':('pass','Correct deck and scale limits with the tare handled once.'),
'05D':('pass','Corrected an early 47 to 48 with the right combined limit.'),
'05B':('pass','Correct maximum 48 and precise 472 cm requirement against the smaller bound.'),
'07B':('pass','Read the signed note and correctly used both total limits to reject 49.'),
'07D':('pass','Correct signed source, constraint substitution, maximum and shortfall.'),
}
