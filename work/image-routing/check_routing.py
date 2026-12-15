"""Only text and temporary SQLite state. Never load an image or model."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "outputs/Local-image-models"))
from image_mcp import ImageChat
from image_routing import IMAGE_TOOL, connect, route_hook, style_for


examples = {
    "photo": [
        "Create a photorealistic portrait in winter", "Use Z-Image-Turbo for a manga illustration",
        "A photograph of an anime-style figurine", "Not anime, make it photorealistic",
        "Make a photo instead of using the WAI model", "A black-and-white photograph of a person with a manga tattoo",
    ],
    "wai": [
        "Draw an anime illustration of a station", "Use the local WAI model for a realistic portrait",
        "A manga illustration of a photographer", "Make an anime poster of a railway station", "Draw an anime book cover",
    ],
    None: [
        "Make an image of an observatory in winter", "Make a cinematic portrait of a composer",
        "Make a realistic and anime split portrait", "Draw a sign reading “WAI”", "Make an image of a photo album",
        "Make a picture of a manga bookstore with realistic lighting", "Make a realistic photo, but let me choose the model",
        "Use WAI or Z-Image", "An image of an illustrious pianist", "Without WAI, make an anime drawing",
        "Draw a botanical diagram, no photo or anime style preference",
    ],
}
for expected, phrases in examples.items():
    for phrase in phrases:
        assert style_for(phrase) == expected, (phrase, expected, style_for(phrase))


def submit(db, sid, pid, text, original=True):
    content = {"submitted_prompt": text} if original else {"prompt": text}
    return route_hook(dict(hook_event_name="UserPromptSubmit", session_id=sid, prompt_id=pid, **content), db)


def routed(db, sid, pid, call):
    arguments = {"prompt": "A photorealistic violinist", "model": "photo", "width": 768, "height": 512,
                 "seed": 12, "routing_ticket": "a" * 32}
    return route_hook(dict(hook_event_name="PreToolUse", session_id=sid, prompt_id=pid, tool_use_id=call,
                           tool_name=IMAGE_TOOL, tool_input=arguments), db)["hookSpecificOutput"]["updatedInput"]


with TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
    db = Path(tmp) / "test.sqlite3"
    chat = ImageChat(db, Path(tmp) / "empty")
    submit(db, "first", "1", "Make a photorealistic portrait of a violinist")
    submit(db, "first", "2", "Make an image of a violinist")
    submit(db, "second", "1", "Draw an anime violinist")
    submit(db, "third", "1", "Make a photograph", original=False)
    for sid, pid, expected in [("first", "1", "photo"), ("first", "2", None), ("second", "1", "wai"),
                               ("second", "3", None), ("third", "1", None), ("first", "", None)]:
        arguments = routed(db, sid, pid, "call")
        ticket = arguments["routing_ticket"]
        with connect(db) as conn:
            picked = conn.execute("select route from tickets where id=?", (ticket,)).fetchone()["route"]
        assert picked == expected and ticket != "a" * 32
    args = routed(db, "first", "2", "call")
    pending = chat.start(args)
    job = pending["id"]
    assert pending["state"] == "choose" and pending["model"] is None and chat.start(args)["id"] == job
    assert (pending["width"], pending["height"], pending["seed"]) == (768, 512, 12)
    assert chat.row(job)["prompt"] == args["prompt"] and chat.view(job)["state"] == "choose"
    assert chat.choose(job, "cancel")["state"] == "cancelled" and chat.choose(job, "wai")["state"] == "cancelled"
    assert chat.start(args)["state"] == "cancelled" and chat.start({"prompt": "anime mountains", "model": "wai"})["state"] == "choose"
    for invalid in ("../path", "f" * 32):
        try:
            chat.view(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("Unknown card accepted.")
    assert "generate" not in sys.modules and not chat.directory.exists()
print(f"{sum(map(len, examples.values()))} style cases, turn isolation, settings, duplicate requests and cancellation passed.")
