"""Local image generation and its interactive Qwen Code Desktop chat card."""
import base64
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import threading
import time
import uuid

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from image_routing import MODELS, connect

CARD_URI = "ui://local-images/image-card.html"
CARD_MIME = "text/html;profile=mcp-app"
CHUNK = 240 * 1024
MAX_PNG = 12 * 1024 * 1024  # Larger than an uncompressed 1536-square RGBA frame.
ID = {"type": "string", "pattern": "^[0-9a-f]{32}$"}
DIMENSION = {"type": "integer", "minimum": 256, "maximum": 1536, "multipleOf": 64}


def schema(properties, required):
    return {"type": "object", "properties": properties, "required": required, "additionalProperties": False}


TOOLS = [
    {
        "name": "generate",
        "description": (
            "Create a local image and show it inside this conversation. Call once with the user's "
            "subject and any requested dimensions or seed. Preserve their intended style; the "
            "Desktop card handles unclear styles and model choices. When it awaits a choice, stop."
        ),
        "inputSchema": schema({
            "prompt": {"type": "string", "minLength": 1, "maxLength": 7000},
            "model": {"type": "string", "enum": list(MODELS), "description": "Optional style hint only."},
            "width": DIMENSION, "height": DIMENSION, "seed": {"type": "integer"},
            "routing_ticket": {**ID, "description": "Supplied by the Desktop hook. Omit when calling."},
        }, ["prompt"]),
        "_meta": {"ui": {"resourceUri": CARD_URI, "visibility": ["model"]}},
    },
    {
        "name": "choose",
        "description": "Apply the user's selection to one pending image card.",
        "inputSchema": schema({"id": ID, "choice": {"type": "string", "enum": [*MODELS, "cancel"]}}, ["id", "choice"]),
        "_meta": {"ui": {"visibility": ["app"]}},
    },
    {
        "name": "read_view",
        "description": "Read this image card's status or a bounded part of its own generated PNG.",
        "inputSchema": schema({"id": ID, "offset": {"type": "integer", "minimum": 0}}, ["id"]),
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
        "_meta": {"ui": {"visibility": ["app"]}},
    },
]
RESOURCE = {"uri": CARD_URI, "name": "Local image picker and preview", "mimeType": CARD_MIME}


class ImageChat:
    def __init__(self, database=None, directory=None):
        self.database = database
        self.directory = Path(directory or BASE / "generations")

    def row(self, job_id):
        if not isinstance(job_id, str) or not re.fullmatch(ID["pattern"], job_id):
            raise ValueError("Invalid image card.")
        with connect(self.database) as db:
            row = db.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if row is None:
            raise ValueError("This image card could not be found.")
        return row

    def snapshot(self, row):
        result = {key: row[key] for key in ("id", "state", "model", "seed", "width", "height")}
        if row["result"]:
            result.update(json.loads(row["result"]))
        if result["state"] == "rendering" and time.time() - row["updated"] > 1200:
            result.update(state="failed", error="The renderer stopped reporting. Send a new image request to try again.")
        return result

    def start(self, args):
        prompt = args.get("prompt")
        if not isinstance(prompt, str) or not 1 <= len(prompt.strip()) <= 7000:
            raise ValueError("Use a prompt of 1–7000 characters.")
        w, h, seed = args.get("width", 1024), args.get("height", 1024), args.get("seed", 617293)
        if any(type(d) is not int or d % 64 or not 256 <= d <= 1536 for d in (w, h)):
            raise ValueError("Use dimensions from 256 to 1536 in multiples of 64.")
        if type(seed) is not int or not -(2**31) <= seed < 2**31:
            raise ValueError("Use an integer seed in the signed 32-bit range.")
        ticket = args.get("routing_ticket")
        with connect(self.database) as db:
            db.execute("BEGIN IMMEDIATE")
            verified = None
            if isinstance(ticket, str) and re.fullmatch(ID["pattern"], ticket):
                verified = db.execute("SELECT * FROM tickets WHERE id = ?", (ticket,)).fetchone()
            if verified:
                old = db.execute("SELECT * FROM jobs WHERE ticket = ?", (ticket,)).fetchone()
                if old:
                    return self.snapshot(old)
            model = verified["route"] if verified else None
            job_id = uuid.uuid4().hex
            db.execute(
                "INSERT INTO jobs (id,ticket,prompt,width,height,seed,state,updated) VALUES (?,?,?,?,?,?,?,?)",
                (job_id, ticket if verified else None, prompt, w, h, seed, "choose", time.time()),
            )
        return self.choose(job_id, model) if model else self.snapshot(self.row(job_id))

    def choose(self, job_id, choice):
        if choice not in (*MODELS, "cancel"):
            raise ValueError("Choose an available model or cancel.")
        self.row(job_id)
        with connect(self.database) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
            retry = (row["state"] == "failed" and choice == row["model"]
                     and json.loads(row["result"] or "{}").get("retryable"))
            # A retry is offered only after a known GPU handoff failure, before
            # the renderer starts. Two windows cannot claim the same request.
            if row["state"] != "choose" and not retry:
                return self.snapshot(row)
            state = "cancelled" if choice == "cancel" else "rendering"
            db.execute("UPDATE jobs SET state=?, model=?, result=NULL, updated=? WHERE id=?",
                       (state, None if choice == "cancel" else choice, time.time(), job_id))
        row = self.row(job_id)
        if choice == "cancel":
            return self.snapshot(row)
        filename = self.directory / f"{choice}-{job_id}.png"
        try:
            from generate import generate  # Only a confirmed, new render imports the GPU pipeline.
            info = generate(choice, row["prompt"], filename, row["seed"], row["width"], row["height"],
                            announce=False, warm_text=False)
            state = "ready"
            result = {"image": str(filename), "size": info["resolution"], "elapsed_s": info["wall_s_including_model_load"],
                      "sha256": info["sha256"], "backend": "local RTX 4060", "text_restore_error": info.get("text_restore_error")}
        except Exception as exc:
            state = "failed"
            reason = str(exc) or type(exc).__name__
            retryable = reason.startswith(("Another local model operation is using the device",
                                           "A local weight experiment is currently using the GPU",
                                           "The local text server is busy",
                                           "The text server could not release GPU memory"))
            result = {"error": reason, "retryable": retryable}
        with connect(self.database) as db:
            db.execute("UPDATE jobs SET state=?, result=?, updated=? WHERE id=?",
                       (state, json.dumps(result), time.time(), job_id))
        return self.snapshot(self.row(job_id))

    def view(self, job_id, offset=None):
        info = self.snapshot(self.row(job_id))
        if info["state"] != "ready" or offset is None:
            return info
        if type(offset) is not int or offset < 0 or offset % CHUNK:
            raise ValueError("Invalid preview offset.")
        # Only successful jobs in this database have a preview. Never accept a
        # path from the card or the model, or enumerate images from disk.
        root = self.directory.resolve()
        path = (root / f"{info['model']}-{job_id}.png").resolve(strict=True)
        if path.parent != root:
            raise ValueError("Preview is outside the generation directory.")
        with path.open("rb") as source:
            source.seek(0, 2)
            total = source.tell()
            if not 0 <= offset < total <= MAX_PNG:
                raise ValueError("The PNG is outside the inline preview limits.")
            source.seek(offset)
            data = source.read(CHUNK)
        info.update(offset=offset, total=total, data=base64.b64encode(data).decode("ascii"))
        return info

    def call(self, name, args):
        if name == "generate":
            return self.start(args)
        if name == "choose":
            return self.choose(args["id"], args["choice"])
        if name == "read_view":
            return self.view(args["id"], args.get("offset"))
        raise ValueError("Unknown local image tool.")


def tool_result(info):
    state = info["state"]
    if state == "ready":
        message = f"Generated with {MODELS[info['model']]}. Saved PNG: {info['image']}"
    elif state == "choose":
        message = "The in-chat picker is waiting for the user to choose Z-Image Photo or WAI Illustrious."
    elif state == "failed":
        message = "Image generation failed. " + info["error"]
    elif state == "cancelled":
        message = "Image request cancelled."
    else:
        message = "This image is already rendering."
    return {"content": [{"type": "text", "text": message}], "structuredContent": info}


WRITE_LOCK = threading.Lock()


def send(message):
    line = (json.dumps(message, ensure_ascii=True, separators=(",", ":")) + "\n").encode("utf-8")
    with WRITE_LOCK:
        sys.stdout.buffer.write(line)
        sys.stdout.buffer.flush()


@contextmanager
def render_progress(token):
    stop = threading.Event()

    def heartbeat():
        count = 0
        while not stop.wait(8):
            count += 1
            send({"jsonrpc": "2.0", "method": "notifications/progress",
                  "params": {"progressToken": token, "progress": count, "message": "Waiting for the local image renderer."}})

    thread = None
    if token is not None:
        thread = threading.Thread(target=heartbeat, daemon=True)
        thread.start()
    try:
        yield
    finally:
        stop.set()
        if thread:
            thread.join()


def serve():
    os.chdir(Path(__file__).resolve().parent)
    chat = ImageChat()
    for raw in sys.stdin.buffer:
        rpc = {}
        try:
            rpc = json.loads(raw)
            if "id" not in rpc:
                continue
            method, params = rpc.get("method"), rpc.get("params", {})
            if method == "initialize":
                out = {"protocolVersion": params.get("protocolVersion", "2025-11-25"),
                       "capabilities": {"tools": {}, "resources": {}}, "serverInfo": {"name": "local_images", "version": "2.0"}}
            elif method in ("ping", "resources/templates/list", "resources/list", "tools/list"):
                out = {"resources/list": {"resources": [RESOURCE]}, "resources/templates/list": {"resourceTemplates": []},
                       "tools/list": {"tools": TOOLS}}.get(method, {})
            elif method == "resources/read" and params.get("uri") == CARD_URI:
                html = (BASE / "image-card.html").read_text(encoding="utf-8")
                out = {"contents": [{**RESOURCE, "text": html, "_meta": {"ui": {"prefersBorder": True}}}]}
            elif method == "tools/call":
                try:
                    name = params["name"]
                    token = params.get("_meta", {}).get("progressToken") if name in ("generate", "choose") else None
                    with render_progress(token):
                        out = tool_result(chat.call(name, params.get("arguments", {})))
                except (ValueError, OSError, TypeError, KeyError, sqlite3.Error) as exc:
                    out = {"isError": True, "content": [{"type": "text", "text": str(exc)}]}
            else:
                send({"jsonrpc": "2.0", "id": rpc["id"], "error": {"code": -32601, "message": "Unknown method or resource."}})
                continue
            send({"jsonrpc": "2.0", "id": rpc["id"], "result": out})
        except (ValueError, TypeError, KeyError) as exc:
            send({"jsonrpc": "2.0", "id": rpc.get("id") if isinstance(rpc, dict) else None,
                  "error": {"code": -32602, "message": str(exc)}})


if __name__ == "__main__":
    serve()
