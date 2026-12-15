# Qwen clarification and stock GPU research

Start with outputs/Qwen4-clarification-4060/explorer.html for an offline visual comparison. Its tabs separate the agent and GPU experiments. Read report.md and backend.md for procedures and limitations.

Run `python -B -S -X utf8 work/qop12/verify12.py` from this extracted root with Python 3.11 or later, assertions enabled and SQLite. Tested on Python 3.14. The verifier checks saved evidence and calculations without starting a model, evaluating candidate code or accessing the internet.

To recompute activity intervals as well, extract gpu-activity-raw.zip into a new folder. Run `python -B -S -X utf8 work/qop12/verify12.py path/to/that/folder`. The Windows activity records are 32-byte little-endian records. They store unsigned 64-bit start time, end time and byte count followed by 32-bit operation index and stream id. Each .tsv is its matching name dictionary. The timing collector recorded names, durations and copy sizes only. It did not read application data or memory contents.

Collection scripts document how the original tests ran. They depend on the original Windows installation, release executable, installed model, native agent and local benchmark services. Do not launch the collection or installation scripts from the export. Only the verification path is standalone. The kit omits executables, model weights, host configuration, downloads and private user data. A manifest checks integrity relative to that manifest.

Uses RustingStrata by Vasyl Trefilov. See LICENSE.md.
