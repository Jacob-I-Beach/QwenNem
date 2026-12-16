# Public web reader candidate

[Report](report.md) · [Offline explorer](explorer.html) · [Implementation notes](methods.md) · [Proposed guidance](guidance.md)

The prototype is staged separately. This study left the running assistant and its settings alone. The public release contains only synthetic examples and measurements on public documents.

Open **explorer.html** after extracting the study. Try Find Pine followed by Read rate table. The next two tabs show the live reachability test and the search comparison. The viewer makes no network requests.

To audit the saved results with Python 3.11 or newer, run `python -I -B -S verify31.py` from the study directory. The offline verifier checks the [manifest](SHA256SUMS), query list, target scores, [page receipts](pages.json), traversal totals and [synthetic demonstration](fixture.json). It cannot reconstruct an earlier version of a changing public page.

## Research software

The [server](source/server31.py) implements a local stdio MCP service. The original environment used Python 3.14, lxml 6.0.2 and pypdf 6.13.1. These packages and the installed Desktop runtime are outside this archive. The [regression suite](source/unit31.py) uses a simulated transport with no actual web endpoints. The [online comparison](source/live31.py) needs the historical project layout and does contact the public web. Neither is required for the offline audit.

The optional adapter preserves existing workbench capabilities in a future isolated comparison. Review the [operating limits](methods.md) before that step. No model-side improvement has been measured.
