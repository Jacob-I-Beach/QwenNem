"""Generate new colored shapes for every run; no other media is accepted."""
import base64
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from PIL import Image

WORK = Path(__file__).resolve().parent
APP = WORK.parents[1] / "outputs/Qwen4-local"
FFMPEG = WORK / "decoder-probe/ffmpeg-fixture.exe"


def generated_clip(folder, kind):
    if not folder.resolve().is_relative_to(WORK.resolve()): raise ValueError("not an isolated fixture directory")
    if kind == "phone":
        w, h, fps, seconds = 3840, 2160, 30, 15
        enc = ["-c:v", "libx265", "-preset", "ultrafast", "-pix_fmt","yuv420p10le","-tag:v","hvc1",
               "-x265-params","pools=3:frame-threads=2:log-level=error:keyint=450:min-keyint=450:scenecut=0"]
        ext = "mov"
    elif kind == "screen":
        w, h, fps, seconds = 1920, 1080, 30, 8
        enc = ["-c:v","libx264","-preset","ultrafast","-g","240","-keyint_min","240","-sc_threshold","0"]
        ext = "mp4"
    elif kind == "webm":
        w, h, fps, seconds = 320, 180, 12, 11
        enc = ["-c:v","libvpx-vp9","-deadline","realtime","-cpu-used","8","-live","1"]
        ext = "webm"
    elif kind == "long":
        w, h, fps, seconds = 320, 180, 4, 60
        enc = ["-c:v","libx264","-preset","ultrafast","-g","30"]
        ext = "mp4"
    else: raise ValueError(kind)
    f=seconds/3
    colors=(f"color=c=black:s={w}x{h}:r={fps}:d={seconds},"
            f"drawbox=w=iw:h=ih:color=red:t=fill:enable='lt(t,{f})',"
            f"drawbox=w=iw:h=ih:color=lime:t=fill:enable='between(t,{f},{2*f})',"
            f"drawbox=w=iw:h=ih:color=blue:t=fill:enable='gte(t,{2*f})',"
            "drawbox=x=12:y=12:w=24:h=24:color=white:t=fill")
    path=folder/f"new-{kind}-shapes.{ext}"
    flags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS
    subprocess.run([str(FFMPEG),"-hide_banner","-loglevel","error","-f","lavfi","-i",colors,"-an",
                    "-threads","3",*enc,str(path)],check=True,capture_output=True,timeout=180,creationflags=flags)
    if kind=="phone":
        rotated=folder/"new-portrait-shapes.mov"
        subprocess.run([str(FFMPEG),"-hide_banner","-loglevel","error","-display_rotation:v:0","90","-i",str(path),
                        "-map","0:v:0","-c","copy",str(rotated)],check=True,capture_output=True,timeout=20,creationflags=flags)
        path=rotated
    if kind in ("phone","screen"):
        size=32*1024**2
        with path.open("r+b") as out:
            out.seek(0, os.SEEK_END)
            out.write((size+8).to_bytes(4,"big")+b"free")
            out.truncate(out.tell()+size)
    return path, seconds


def validate_sheets(sheets, duration):
    times, colors = [], []
    for s in sheets:
        pic=Image.open(io.BytesIO(base64.b64decode(s["data"],validate=True))).convert("RGB")
        assert pic.format is None and pic.width > 200 and len(s["times"])>0
        n=len(s["times"]);cols=min(n,3 if pic.width // min(n,3) <= 300 and pic.height>700 else 2)
        rows=(n+cols-1)//cols;tile_w=pic.width//cols;tile_h=(pic.height-40)//rows
        for j, stamp in enumerate(s["times"]):
            xy=((j%cols)*tile_w+tile_w//2,40+(j//cols)*tile_h+(tile_h-36)//2)
            rgb=pic.getpixel(xy)
            assert max(rgb)>120, (xy,pic.size,rgb)
            colors.append(rgb.index(max(rgb)));times.append(stamp)
    assert len(times)==12 and times==sorted(set(times)) and times[0]==0 and times[-1]>duration-.35,(times,duration)
    assert colors==sorted(colors) and set(colors)=={0,1,2},colors
    return times,colors


if __name__=="__main__":
    with tempfile.TemporaryDirectory(dir=WORK,prefix="native-shapes-") as folder:
        for kind in (sys.argv[1:] or ["screen","phone","webm","long"]):
            p,duration=generated_clip(Path(folder),kind);started=time.monotonic()
            with p.open("rb") as source:
                result=subprocess.run([sys.executable,"-I","-B",str(APP/"tools/native_video.py")],stdin=source,
                                      capture_output=True,timeout=90,creationflags=subprocess.CREATE_NO_WINDOW)
            events=[json.loads(l) for l in result.stdout.splitlines()]
            if result.returncode or not events or events[-1]["event"]!="done":
                raise RuntimeError((result.returncode,[e for e in events if e.get("event")!="sheet"],
                                    result.stderr.decode(errors="replace")[-800:]))
            samples=[e for e in events if e["event"]=="sheet"]
            times,_=validate_sheets(samples,duration)
            print(kind,"seconds",duration,"native decode seconds",round(time.monotonic()-started,2),
                  "input MiB",round(p.stat().st_size/1024**2,1),"frame count",len(times),"end PTS",times[-1],flush=True)
