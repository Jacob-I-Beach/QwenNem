"""Read only this request's input stream. Emit progress and timestamped JPEG sheets."""
import base64
from fractions import Fraction
import io
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import time

VENDOR = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).resolve().parents[1] / "runtime/native-video"
sys.path.insert(0, str(VENDOR))
import av
from PIL import Image, ImageDraw, ImageFont

MAX_INPUT = 2 * 1024**3
FORMATS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi,mpeg,mpegts,asf,ogg,flv,m4v,h264,hevc,av1"
av.logging.set_level(av.logging.PANIC)


class ClipError(Exception):
    pass


def emit(event, **values):
    print(json.dumps({"event": event, **values}, separators=(",", ":"), allow_nan=False), flush=True)


def open_clip(source):
    source.seek(0)
    def deny_external(*args):
        raise PermissionError("External media references are disabled.")
    return av.open(source, mode="r", io_open=deny_external, options={
        "format_whitelist": FORMATS, "protocol_whitelist": "pipe", "enable_drefs": "0",
    })


def video_track(container):
    for stream in container.streams.video:
        if stream.disposition & av.stream.Disposition.attached_pic:
            continue
        codec = stream.codec_context
        if codec.width and codec.height:
            if codec.width * codec.height > 70_000_000:
                raise ClipError("frame_size")
            codec.thread_count = min(os.cpu_count() or 1, 4)
            codec.thread_type = "AUTO"
            return stream
    raise ClipError("no_video")


def clip_length(source):
    with open_clip(source) as container:
        stream = video_track(container)
        if stream.duration and stream.time_base:
            return float(stream.duration * stream.time_base)
        # Format duration may belong to a longer audio track. Packet timestamps
        # also cover recordings whose muxer never wrote a duration header.
        emit("progress", phase="indexing")
        first, last, beat = math.inf, -math.inf, time.monotonic()
        for packet in container.demux(stream):
            if packet.pts is not None and packet.time_base:
                first = min(first, float(packet.pts * packet.time_base))
                last = max(last, float((packet.pts + (packet.duration or 0)) * packet.time_base))
            if time.monotonic() - beat > 1:
                emit("progress", phase="indexing")
                beat = time.monotonic()
        if last > first:
            return last - first
        return (container.duration or 0) / av.time_base


def targets(duration):
    if duration <= 0: raise ClipError("missing_timeline")
    count = min(12, max(2, math.ceil(duration * 2) + 1))
    return [i * duration / (count - 1) for i in range(count)]


def scaled_image(frame, stream):
    angle = frame.rotation % 360
    sar = float(stream.sample_aspect_ratio or Fraction(1, 1))
    w, h = frame.width * (sar if sar > 0 else 1), frame.height
    limit_w, limit_h = (440, 600) if angle in (90, 270) else (600, 440)
    scale = min(1, limit_w / w, limit_h / h)
    image = frame.to_image(width=max(1, round(w * scale)), height=max(1, round(h * scale)))
    if angle:
        image = image.rotate(angle, expand=True)
    return image


def timestamp(frame, index, stream):
    if frame.pts is not None and frame.time_base is not None:
        return float(frame.pts * frame.time_base)
    if index is not None and stream.average_rate:
        return index / float(stream.average_rate)
    raise ClipError("missing_timeline")


def sample_clip(source, duration, use_index):
    desired = targets(duration)
    samples = []
    with open_clip(source) as container:
        stream = video_track(container)
        decoded = container.decode(stream)
        first = next(decoded, None)
        if first is None: raise ClipError("no_frames")
        origin = timestamp(first, 0, stream)
        def keep(frame, t):
            t = max(0.0, t)
            if not samples or t > samples[-1][0] + .0001:
                samples.append((t, scaled_image(frame, stream)))
                emit("progress", phase="sampling", completed=len(samples), total=len(desired))
        keep(first, 0.0)
        if use_index:
            for index, target in enumerate(desired[1:], 1):
                final = index == len(desired) - 1
                seek = max(0, target - 1) if final else target
                container.seek(int((origin + seek) / stream.time_base), stream=stream, backward=True)
                chosen = None
                for frame in container.decode(stream):
                    t = timestamp(frame, None, stream) - origin
                    chosen = (frame, t)
                    if not final and t >= target: break
                if chosen is None: raise ClipError("index_unusable")
                keep(*chosen)
            if len(samples) < 2: raise ClipError("index_unusable")
        else:
            # Phone clips are normally shorter than a single long GOP. Decode
            # once from start to finish and retain only the nearest display frames.
            slot, previous, previous_t = 1, first, 0.0
            beat = time.monotonic()
            for idx, frame in enumerate(decoded, 1):
                t = timestamp(frame, idx, stream) - origin
                while slot < len(desired) - 1 and t >= desired[slot]:
                    if desired[slot] - previous_t <= t - desired[slot]:
                        keep(previous, previous_t)
                    else:
                        keep(frame, t)
                    slot += 1
                previous, previous_t = frame, t
                if time.monotonic() - beat > 1:
                    emit("progress", phase="sampling", completed=len(samples), total=len(desired))
                    beat = time.monotonic()
            keep(previous, previous_t)
    return samples


def label(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 60000}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def sheets(samples, duration):
    w, h = samples[0][1].size
    face = ImageFont.load_default(size=20)
    for start in range(0, len(samples), 6):
        group = samples[start:start + 6]
        cols = min(len(group), 2 if w >= h else 3)
        tile_w, tile_h = max(224, w), h + 36
        atlas = Image.new("RGB", (cols * tile_w, 40 + math.ceil(len(group) / cols) * tile_h), "#101216")
        draw = ImageDraw.Draw(atlas)
        draw.text((8, 5), "Video  |  " + label(duration), font=face, fill="white")
        for j, (when, pic) in enumerate(group):
            x, y = j % cols * tile_w, 40 + j // cols * tile_h
            if pic.size != (w, h): pic.thumbnail((w, h))
            atlas.paste(pic, (x + (tile_w - pic.width) // 2, y))
            draw.text((x + 7, y + h + 4), f"{start+j+1}/{len(samples)}   {label(when)}", font=face, fill="white")
        encoded = io.BytesIO()
        atlas.save(encoded, format="JPEG", quality=87)
        poster = group[len(group) // 2][1].copy()
        poster.thumbnail((224, 168))
        small = io.BytesIO()
        poster.save(small, format="JPEG", quality=80)
        emit("sheet", start=start, total=len(samples), duration=duration,
             times=[round(t, 4) for t, _ in group], mime="image/jpeg",
             data=base64.b64encode(encoded.getvalue()).decode("ascii"),
             poster=base64.b64encode(small.getvalue()).decode("ascii"))


def main():
    emit("progress", phase="reading")
    # TemporaryFile on Windows is delete-on-close, including when the daemon
    # cancels the worker. Small clips never spill to disk.
    with tempfile.SpooledTemporaryFile(max_size=24 * 1024**2, mode="w+b") as source:
        size = 0
        while chunk := sys.stdin.buffer.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_INPUT: raise ClipError("too_large")
            source.write(chunk)
        if not size: raise ClipError("unreadable")
        emit("progress", phase="opening")
        duration = clip_length(source)
        indexed = duration > 45
        try:
            samples = sample_clip(source, duration, indexed)
        except (av.FFmpegError, ClipError) as exc:
            if not indexed or (isinstance(exc, ClipError) and str(exc) != "index_unusable"): raise
            samples = sample_clip(source, duration, False)
    duration = max(duration, samples[-1][0])
    emit("progress", phase="rendering")
    sheets(samples, duration)
    emit("done", frames=len(samples))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
    except ClipError as error:
        emit("error", code=str(error))
    except (av.FFmpegError, OSError, ValueError, OverflowError):
        emit("error", code="unreadable")
