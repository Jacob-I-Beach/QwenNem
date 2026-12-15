# Selective answer experiment

Open **outputs/Qwen4-selective-answer/explorer.html** in a browser or read **outputs/Qwen4-selective-answer/report.md**. The dashboard works offline. The first table uses the mechanical task scores. The manual checks are in review.json and in the flagged cases.

From the extracted root, run `python -B -S -X utf8 work/qop9/verify9.py` using Python 3.11 or later, assertions enabled and SQLite. The verifier was tested on Python 3.14. It checks hashes, recalculates the grades from the export, checks numerical and iterator counterexamples and verifies the recorded decision and recovery paths without a model or internet connection.

Only the verification and analysis stages are portable. The Windows collection scripts illustrate the actual method and require the pinned local agent, installed model, local dependencies and earlier test environment. Do not launch the live drivers from an extracted copy. This kit contains no model, actual user transcripts, video, passwords or private workspace files. Excerpts from live public reads are represented by their hashes and checked terms. The abridged export cannot reconstruct every model input. Files selected from previous stages support reproduction of checks. The manifest detects changes relative to that manifest.

Uses RustingStrata by Vasyl Trefilov. See LICENSE.md for the upstream notice.
