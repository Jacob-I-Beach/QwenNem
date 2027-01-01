# Can a supplied homepage close the passage gap?

**On 12 new questions, the installed search and a supplied homepage with up to two link reads each delivered the required fact zero times. A supplied exact page delivered it nine times.** The sample tests one route for finding publisher evidence. It does not measure whether a model could answer correctly.

| Input to the installed tools | Publisher reads | Questions with an opened page | Questions with support |
|---|---:|---:|---:|
| Unscoped search, first eligible publisher lead among three | 1 | 1 | 0 |
| Supplied homepage | 12 | 11 | 0 |
| Homepage and first matching link | 22 | 11 | 0 |
| Homepage and up to two matching links | 32 | 11 | 0 |
| Supplied exact reference | 12 | 11 | 9 |

All rows use the same 12 questions. The homepage rows are cumulative views of the same run. Do not add their costs. The search row also costs 12 index searches. A failed publisher read is an attempt. An absent lead costs no publisher read. The 45 publisher reads and 36 index calls used 81 distinct download signatures. The installed CPU passage locator returned scores in all 43 invocations.

## What the tools saw

The primary protocol, questions, controls and scoring patterns were fixed before live capture. The subjects cover three transit, three culture, three wildlife and three local service questions. Each has a distinct publisher excluded from the earlier public panels. All questions and reference URLs are in [the summary](summary.json).

An isolated Local process used installed Studio personal indexes and read only public text. Each question had one unscoped search. Its selector knew the expected publisher and could read the first eligible exact-host URL in the first three results. Studio marked every search as non-evidence. Four searches produced leads and eight had only weak matches. Just one of the four included the target host.

On a separate turn the tool received the publisher homepage. The selector saw only the question, the publisher and the labels and destinations in Studio's delivered link list. It ranked labels by the number of overlapping distinct non-filler words, ignoring case and normalizing simple plurals. Ties followed displayed order. It skipped blank labels, zero overlaps, duplicate destinations, external hosts, query strings, actions and non-text paths. Ten questions produced two eligible links each. The two remaining questions produced none.

The first process had no access to the reference list or scoring expressions. A second isolated process supplied the known URLs as controls with the same question as focus. No credentials, generative models, rendered browser, media downloads or repeated lookups were used.

A hit required a predeclared fact pattern in one body block returned by a successful publisher read. Link labels, titles, headings attached to blocks, snippets and unseen content did not count. No archived excerpt supplied a match. A manual review found the target fact in each of the nine matched blocks. Expressions can miss paraphrases or material spread across blocks.

One index request failed with HTTP 500. The same wildlife publisher returned HTTP 520 on the homepage and its independently specified reference page. All failures remained in the sample. No denial or throttle hold was triggered. The other two unsupported controls opened but did not return the full required fact in a matching block.

## Where the URLs disappeared

This follow-up was designed after the primary run. It used the existing responses offline and changed no scores. Exact matches require the same HTTPS host, path and query, ignoring trailing slashes and fragments.

| Visibility of the verified reference URL | All 12 | Nine with supported controls |
|---|---:|---:|
| Any candidate row parsed from a search provider | 0 | 0 |
| Any Studio search lead shown | 0 | 0 |
| Any textual homepage link extracted by Studio | 4 | 3 |
| Extracted reference with nonzero label overlap | 1 | 1 |
| Reference shown in the homepage reply | 1 | 0 |
| Reference selected for a navigation read | 0 | 0 |

The returned provider responses contained 164 candidate rows across 35 successful responses. Two questions had the expected publisher somewhere in those rows. Studio surfaced six search leads in total. None had the exact URL. The publisher homepages yielded 761 extracted links, including 621 on the expected host. Studio shortened every successful homepage link list and delivered 60 links in total. The single displayed reference had a generic label with no matching question words, and the control for that page did not yield support.

The missing URLs limit what a different ordering of the same visible links could accomplish. The study cannot rule out alternative supporting pages, follow-up searches, other sites or additional hops. A supplied publisher changes the information and the read budget. A supplied exact page is an optimistic control. Results from this small, predominantly US panel are development evidence.

## Verify the arithmetic

Run `python -I -B -S check.py` in the folder containing [the checker](check.py) and [the public results](summary.json). An explicit JSON path also works. The Python standard library suffices. The check recomputes sample sizes, outcomes, paired gains and losses, read costs and the separate follow-up counts. It verifies the captured public flags against fixed hashes. It cannot rejudge passage wording from the public flags alone.

## Reference pages

Independent verification used the following publisher pages. These references define the target URLs. The installed control could fail to deliver relevant text even when the reference was independently accessible.

- Transit covered the [Seattle Center Monorail history](https://www.seattlemonorail.com/about-the-monorail/), [Portland Aerial Tram travel times](https://www.gobytram.com/hours) and [San Francisco cable car lines](https://www.sfmta.com/getting-around/muni/cable-cars).
- Culture covered [Greenfield Village](https://www.thehenryford.org/visit/venues/greenfield-village), [Gardner Museum admissions](https://www.gardnermuseum.org/visit/admissions) and the [Chicago Sinfonietta founder](https://chicagosinfonietta.org/about/paul-freeman/).
- Wildlife covered [Monterey Bay Aquarium sea otters](https://www.montereybayaquarium.org/animals-the-ocean/animals-a-to-z/sea-otter), [Bat Conservation International](https://www.batcon.org/about-bats/) and [Phillip Island little penguins](https://www.penguins.org.au/conservation/education/nature-notes/little-penguins/).
- Local services covered [Denver library renewals](https://www.denverlibrary.org/content/checkout-limits-renewals), [Chicago Park District beaches](https://www.chicagoparkdistrict.com/facilities/beaches) and [Recology San Francisco sorting](https://www.recology.com/recology-san-francisco/what-goes-where/).
