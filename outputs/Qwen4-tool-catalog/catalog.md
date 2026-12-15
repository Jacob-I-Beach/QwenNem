# Local Qwen’s staged tool catalog

The candidate registers **35 project MCP tools** alongside Qwen Code’s native tools. The daily profile supplies 15. The additional 20 are read-only or computational and become available through native tool discovery. The same quantity, filename or document can be handled by an ordinary native tool when that already settles the request.

| Job | Added tools | What comes back |
|---|---|---|
| Understand and reconcile CSV or TSV tables | `inspect_table`, `filter_rows`, `summarize_column`, `compare_table_keys` | Headers and sample records, exact-value matches, grouped arithmetic with blank counts, or missing and duplicate keys across two tables. |
| Inspect Excel workbooks | `list_worksheets`, `read_cells` | Sheet names and a bounded cell range. Formulas are returned as stored. |
| Read and cite local documents | `document_outline`, `document_excerpt`, `verify_quote`, `pdf_page_text` | Markdown or Word headings, numbered passages, an exact quote location, or one PDF page’s text. Image-only PDF pages return a distinct status. |
| Review potential changes | `diff_text`, `preview_text_change` | A bounded line diff or a dry-run match count, with the original file hashes. |
| Inspect structured settings | `json_lookup`, `json_changes` | An exact JSON Pointer value or changed property and array paths, including missing values. |
| Navigate Python source | `python_outline` | Classes, functions and methods with qualified names and line spans, obtained by parsing syntax. |
| Convert measurements | `convert_units` | A result and exact rational value for supported units of length, mass, time, data, speed or temperature. |
| Work with dates and time | `convert_timezone`, `elapsed_time`, `business_days` | An IANA-zone conversion, signed elapsed time, or weekday count with explicitly supplied holidays. |
| Compare supplied release numbers | `compare_versions` | Semantic-version ordering. A claim about which release exists or supports a feature is a source-reading task. |

The existing four MCP servers provide current-source search and reading, workspace inventory and read-back, bounded Python, local notes and linked records, project checks, and image generation, selection and display. Native Desktop continues to provide capabilities such as file editing and asking the user a question. The staged catalog adds no network route or shell permission.

## Choosing the right action

“Jello, how are you?” has the shape of a greeting. “I made lime jello” names a food. In “read jello.json,” the same letters identify a file. The candidate prompt uses the purpose of the sentence and the likely consequence of a correction. A model or version whose identity changes the answer keeps its exact spelling. When the requested attribute is a current external fact, Qwen should open a relevant primary source and cite it. For a local file or a supplied excerpt, its evidence is in the workspace. An incidental product name in an arithmetic question adds no research requirement. [Staged instructions](profile/QWEN.md)

The prompt gives a short map of capabilities. Parameter definitions arrive when an operation is discovered. Under the matched integration-test settings, both profiles sent **18 initial tool schemas occupying 21,339 serialized characters**. None of the 20 new schemas was initially inlined. A scripted Desktop request discovered `summarize_column` using ordinary descriptive words, invoked it on the active workspace, and received the independently checked subtotal. This measures schema exposure and wiring. The real-model experiment measures selection and completion. [Native wiring receipt](desktop-wiring.json) · [Expanded schema catalog](tool-list.json)

## What was verified

Every new operation was exercised through its stdio MCP endpoint in a disposable workspace. The test returned 27 expected successes and 13 expected errors across the 20 tools. Checks included a missing quote, formula preservation, a daylight-saving fold, JSON Pointer escapes, duplicate table keys, an out-of-workspace path, a ticket issued for the wrong tool, and an expired ticket. The fixture files retained their original hashes. Eighteen prompt-cue cases covered plain language, exact names, offline requests, file references and incidental mentions. [CPU checks](cpu-checks.json)

The candidate profile is staged beside the daily profile. It has a separate notebook, its own settings and a copy of the two existing local skills. The daily prompt and settings remain available at their recorded hashes for the paused supervision study. [Candidate manifest](candidate-manifest.json) · [Frozen live-test design](routing-design.json)

To try the profile in its own native session, close the existing Qwen Desktop window normally and open the catalog launcher. The ordinary launcher returns to the daily profile and its existing phone setup. The catalog launcher’s configuration check was verified without interrupting the current window. Open Catalog Desktop *(separate artifact)* · [Live RTX 4060 comparison](live-results.md)
