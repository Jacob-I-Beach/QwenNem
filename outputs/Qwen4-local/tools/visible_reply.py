"""Request one visible conclusion if a normal turn ends with only private reasoning."""
import json
from pathlib import Path
import re
import sys

THINK = re.compile(r"<think\b[^>]*>.*?(?:</think>|$)", re.I | re.S)
FINISH = (
    "Finish this turn with a concise visible assistant reply using the evidence already obtained. "
    "If the next step genuinely needs the user's decision, ask one clear question in the conversation. "
    "Leave internal deliberation private and avoid repeating completed tools."
)


def may_request_visible_reply(event, native_empty):
    """Read only the bounded tail of this chat when the reported final text is empty."""
    session = event.get("session_id")
    prompt_id = event.get("prompt_id")
    path = event.get("transcript_path")
    if not all(isinstance(value, str) and value for value in (session, prompt_id, path)):
        return False
    try:
        with Path(path).open("rb") as handle:
            end = handle.seek(0, 2)
            start = max(0, end - 128 * 1024)
            handle.seek(start)
            if start: handle.readline(128 * 1024)
            lines = handle.read(128 * 1024).splitlines()
        has_private_part = False
        for line in reversed(lines):
            entry = json.loads(line)
            if entry.get("sessionId") != session: continue
            kind = entry.get("type")
            if kind == "user":
                prompt = " ".join(p.get("text", "") for p in entry.get("message", {}).get("parts", [])
                                  if isinstance(p.get("text"), str))
                silent = re.search(r"\b(?:do not reply|don't reply|no (?:reply|response) (?:needed|required)|return nothing)\b", prompt, re.I)
                return (native_empty or has_private_part) and not silent and prompt_id in (entry.get("promptId"), entry.get("daemonPromptId"))
            if kind != "assistant": continue
            parts = entry.get("message", {}).get("parts", [])
            for part in parts:
                # A card or native question can already be the user-facing output.
                call = part.get("functionCall")
                if call:
                    name = call.get("name")
                    if name == "tool_call":
                        name = (call.get("args") or {}).get("name")
                    if name in ("ask_user_question", "mcp__local_images__generate", "publish_artifact"):
                        return False
                text = part.get("text")
                if part.get("thought") or (isinstance(text, str) and THINK.search(text)):
                    has_private_part = True
                if not native_empty and isinstance(text, str) and not part.get("thought") and THINK.sub("", text).strip():
                    return False
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return False


def on_stop(event):
    if event.get("hook_event_name") != "Stop" or event.get("stop_hook_active") is not False:
        return {}
    text = event.get("last_assistant_message")
    if not isinstance(text, str):
        return {}
    # The pinned ACP host emits this sentinel before the empty assistant
    # record is necessarily flushed to the transcript.
    native_empty = text.strip() == "[no response text]"
    if not native_empty and THINK.sub("", text).strip():
        return {}
    if may_request_visible_reply(event, native_empty):
        return {"decision": "block", "reason": FINISH}
    return {}


if __name__ == "__main__":
    print(json.dumps(on_stop(json.load(sys.stdin.buffer))))
