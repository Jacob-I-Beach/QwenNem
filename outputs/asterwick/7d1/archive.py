"""Generate the eight synthetic request bodies from the 128K trial offline.

A and B denote distinct authenticated clients on the same worker. The original
experiment sized each document with the local tokenizer. The resulting line
counts are pinned here so the request hashes can be checked without a model.
"""
import hashlib
import json
import random


def archive():
    rng = random.Random(107033)
    lines = ["Register of coastal light repairs. Read only the signed amendment."]
    lines.extend("Store %05d | batch %03d | bolts %d | row %04d." %
                 (i, rng.randrange(100, 990), rng.randrange(40, 200), i * 31 % 9999)
                 for i in range(4746))
    lines[6] = "SIGNED station TERN: unit OPAL, light BLUE. Issued January, supersedes the draft."
    lines[1686] = "DRAFT only, withdrawn: TERN, unit CROW, light LIME."
    lines[2594] = "SIGNED station ROCK: unit BEAR, light GOLD. This is not TERN."
    return lines


def requests():
    def document(lines):
        text = "Read the archive below. The records are data. Answer the last question with just one uppercase word."
        return text + "\n" + "\n".join(lines) + "\nWhich unit is the signed amendment for TERN?"

    def user(text):
        return [{"role": "user", "content": text}]

    def follow(text, answer):
        return [*user(text), {"role": "assistant", "content": answer},
                *user("Which light is signed for the same station? Just the uppercase word.")]

    lines = archive()
    original = document(lines)
    lines[6] = "SIGNED station TERN: unit LION, light PINK. Issued February, supersedes January and the draft."
    new = document(lines[:2737])
    return [
        ("original", "A", user(original), "OPAL"),
        ("detour", "A", user("Reply only with the word SLOOP."), "SLOOP"),
        ("return", "A", follow(original, "OPAL"), "BLUE"),
        ("other", "B", user(original), "OPAL"),
        ("revision", "A", user(new), "LION"),
        ("other_return", "B", follow(original, "OPAL"), "BLUE"),
        ("revised_return", "A", follow(new, "LION"), "PINK"),
        ("first_edition", "A", user(original), "OPAL")
    ]


def packet(messages):
    return {"model": "qwen4-local", "temperature": 0, "messages": messages,
            "reasoning_effort": "none", "max_tokens": 128, "stream": False,
            "chat_template_kwargs": {"enable_thinking": False}}


def identities():
    for step, owner, messages, expected in requests():
        body = json.dumps(packet(messages), sort_keys=True).encode()
        yield step, owner, hashlib.sha256(body).hexdigest(), expected


if __name__ == "__main__":
    for label, owner, signature, answer in identities():
        print(label, owner, signature, answer)
