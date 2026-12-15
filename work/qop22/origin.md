# What the previous private audit revealed

This record contains aggregate findings only. No original conversation, personal media or memory store is included.

The observed product-research turn took 896.6 seconds and used 18 foreground requests with 24,771 generated tokens. Requests for 28 URLs produced 18 failures, eight responses without a verified passage and two useful excerpts from the same official page. Four index queries returned 24 entries representing 12 distinct addresses. The later two repeated the earlier sets. No address from those search results was opened. There were no final source links. Twenty-seven permission classifier requests occupied 165.5 seconds inside tool time. Memory-related activity continued for another five minutes after the answer. Record those activities separately. It would be incorrect to add either cost on top of the measured elapsed turn.

The extracted price was present on the source page but the passage omitted its column heading. A separate excerpt ended before the link to a missing pricing rule. The student repeatedly registered that two rates existed, then computed all three examples with one rate. The existing no-match cue and the repeated-open-page monitor did not catch this trajectory. Technically successful retrieval can still fail to add useful evidence.

## Controlled response

- The live reader test supplies the same underlying page with or without preserved headers, section text and navigation. A verified quotation alone cannot establish which subject, unit or condition it describes.
- The research trial tests whether returning information about stale results improves the next decision. It neither forces completion nor disables tools. An independent assessment on shortened evidence tests whether the student can finish from an observation it already had.
- The ordinary adaptive run compares high and direct reasoning against an unchanged selector, followed by a fixed-placement diagnostic. This separates execution variability from the benefit of more reasoning.
- The repeated-action observer is offline only. No new classifier caching, background worker scheduling, memory writes, or broader permission changes have been deployed.

## Public source control

I downloaded two public help pages for a separate CPU test. The parser restored the price columns, provenance and thresholds. An 80-page black-ink paperback on white paper at 8.5 × 11 inches is in the large size band. The US printing charge in this example is $2.84, compared with $2.30 for a regular size. The applicable Amazon.com share changes from 50% at $9.98 to 60% at $9.99. See the [printing table](https://kdp.amazon.com/en_US/help/topic/G201834340), [royalties](https://kdp.amazon.com/en_US/help/topic/G201834330) and [numeric extraction and source hashes](../../outputs/Qwen4-evidence-policy/public-control.json).

With the stated inputs, decimal arithmetic and ordinary Amazon.com distribution, the example royalties for $8.99 and $9.99 are about $1.66 and $3.15 before expenses. The public control and rate examples are a diagnostic for a prior failure. They do not test live market research or establish a seller’s likely earnings.

The simple live reader intentionally declines unsupported merged headers. The [additional grid parser](../../outputs/Qwen4-evidence-policy/source/grid22.py) is a separately tested prototype. It can reject or misinterpret other formats. English field, section, size and marketplace selection in the [public reproducer](../../outputs/Qwen4-evidence-policy/source/public22.py) was authored for this example. A successful calculation in this code does not certify the student or the daily web tool.
