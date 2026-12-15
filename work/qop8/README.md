# Evidence, uncertain actions and undo

Open **outputs/Qwen4-evidence-recovery/explorer.html** locally. The interactive comparison includes 21 situations. Read **report.md** in the same folder for scope, manual review, release and follow-up. Public quotations in the export are abbreviated. The two teacher JSON files contain different information. Keep the key away from the candidate during a comparison.

## Recheck the results offline

From this extracted folder run `python -B -S -X utf8 work/qop8/verify8.py` with Python 3.11 or later, assertions enabled and SQLite FTS5. The tested Windows installation used Python 3.14. The verifier checks file hashes, deterministic tool tests on temporary files, session grades, usage, six register histories, 29 teaching points and 14 answer calls. It needs no credentials, network access, GPU or model server.

This is a receipt and analysis kit. Study sources show how the earlier Desktop experiments worked. Deployment, live sampling, and rebuilding the reference index require the original Windows environment and local dependencies. Do not run the installation or collection code from the archive. The archive excludes model weights, application binaries, private chat history, user profiles, original web excerpts, full inference inputs and mutable indexes. A hash can detect a change relative to a given manifest. It does not certify provenance independently. No teacher was queried through a paid endpoint.

See LICENSE.md for the included upstream notice. Uses RustingStrata by Vasyl Trefilov.
