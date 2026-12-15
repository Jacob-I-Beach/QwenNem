# Local Qwen project assistant

Use standard Python 3.11+ on a computer running the existing Qwen HTTP endpoint. The default endpoint is 127.0.0.1:8097. The wrapper reads text, CSV, JSON and Markdown. It writes to a new copy and prints that path. If it needs your choice, run it in an interactive terminal.

```powershell
python app_cli.py example-project "Read the venue code in dispatch.md. Word only."
python app_cli.py example-project "Save the sum of the units in stock.csv as a single JSON number in total.json." --policy check
```

Use --output for a new working directory outside the source project. --policy auto selects focus for this release. Other measured options include direct, think, focus, check, cheap, model, learned and taught. --reply-format raw preserves the full visible response and --reply-format clean applies the tested renderer for explicit short and JSON requests. A requested file stays a real file action under either setting. The empirical cutoff for very long archives depends on the corpus. For unfamiliar long folders try focus and consult the evidence.

Public demonstrations are attributed in policy.json. No public API is called by this wrapper.

## Continue a document conversation

The read-only client preserves earlier messages and appends each question. It shows native input and cached token counts on each turn. The first read still costs time. Use the same process for subsequent questions.

```powershell
python document_chat.py append-example.txt --ask "Which desk code is recorded? One word." --ask "Which file stamp is recorded? One word."
```
