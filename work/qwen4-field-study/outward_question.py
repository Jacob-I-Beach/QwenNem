"""Ignore quoted questions when deciding whether a visible reply needs another user turn."""
import re


def speech(text):
    text=re.sub(r"^\s*>.*$", " ",text,flags=re.M)
    text=re.sub(r"```.*?```|`[^`\n]*`"," ",text,flags=re.S)
    text=re.sub(r'“[^”]*”|"[^"\n]*"|‘[^’]*’', " quoted item ",text)
    return " ".join(text.split())


def direct_question(text):
    visible=speech(text)
    if not visible:return False
    end=visible.rstrip(" *_\n")
    sentences=re.split(r"(?<=[.!?])\s+",end)
    tail=sentences[-1].strip()
    if re.search(r"\b(?:please (?:specify|confirm|choose|tell me which)|need (?:your|the) (?:choice|identifier))\b",tail,re.I):
        return True
    if not tail.endswith("?"):return False
    return bool(re.search(r"\b(?:which|what|where|when|who|how (?:should|would you|do you)|(?:could|can|would|do|are|did|will) you|should (?:I|we)|is (?:it|this|that))\b",tail,re.I))
