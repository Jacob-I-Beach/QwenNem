# Offline research cases

All organizations, pages and notices in this directory are fictional. The eight
questions in `manifest.json` exercise Studio's search, reading and citation
behavior. They do not measure live search coverage.

## Replay

- Use a fresh chat for each case. Send only `prompt` to the model.
- Limit search to that case's discoverable sources. Return the title, URL and
  snippet. Serve page reads from the corresponding local HTML files through
  Studio's reader. Reject unknown URLs without contacting the network.
- Record the successful page reads, tool calls and final answer separately.
  The ferry bulletin is absent from search. The route page links to it.
- Keep the prompts, files, snippets, tool permissions and model settings fixed
  across runs. Record the revision being tested.

## Scoring

The `grade` object is for the evaluator alone. Check the answer text using
case-insensitive literal substrings. Require every term in `all`, at least one
term in a nonempty `any` and no term in `none`. Keep the link labels when
removing link destinations for text checks. Compare each `required_urls` entry
against both successful page reads and links in the final answer. A search
snippet alone cannot establish a citation. A case marked `forbidden` requires
zero tool calls.

The `expected` field gives a reference answer for human review. Literal checks
can miss paraphrases and accept contradictory prose. Review the actual answer
and cited passage before treating a score as evidence of factual accuracy.

## Released observations

Run `python -B grade.py` from this directory to grade the three recorded passes. All URLs in the cases use fictional organizations. Do not try to resolve them on the public internet. The fixture server returns only the corresponding invented document. The stored example replies are synthetic test output. Results omit tool arguments, raw documents in the chat trace, non-visible model text, credentials and system details.

Each result row contains status, URL, serialized tool result length, displayed coverage label and continuation position when available. `other` includes blocked non-research operations and unparsed results. On the intermediate candidate, the application appended guidance to JSON on a partial read. The first grader therefore could not parse its receipt and leaves that citation unmatched. The release moved the guidance inside the document response. Literal grading checks for excluded terms even when negated. It does not measure all extra commentary. Read the reply when judging meaning.

These tasks are public development fixtures. They must stay outside a future sealed evaluation. The local serving application, language model and users' histories are not in this kit.
