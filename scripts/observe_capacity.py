"""Optional Windows memory and disk observer for a local reproduction.

Reads system totals only. Does not change Windows settings, start an engine,
contact a network service, enumerate user processes or collect prompts.
"""
import argparse
import ctypes
import json
import os
from pathlib import Path
import shutil
import sys
import time

MIB=1024**2
FIELDS=("elapsed_ms","committed_mib","limit_mib","available_mib","free_disk_mib")


def windows_reader():
    if sys.platform != "win32":
        raise OSError("The optional commit and disk probe is Windows-only. The chat benchmark is portable.")
    from ctypes import wintypes as w

    class PerformanceInfo(ctypes.Structure):
        _fields_ = [
            ("size", w.DWORD),
            *((field, ctypes.c_size_t) for field in (
                "total", "limit", "peak", "physical", "available", "cache",
                "kernel", "paged", "nonpaged", "page_size")),
            ("handles", w.DWORD), ("processes", w.DWORD), ("threads", w.DWORD),
        ]

    perf=ctypes.WinDLL("psapi",use_last_error=True).GetPerformanceInfo
    perf.argtypes=(ctypes.POINTER(PerformanceInfo),w.DWORD)
    perf.restype=w.BOOL
    drive=Path(os.environ["SystemRoot"]).anchor
    start=time.monotonic_ns()
    def sample():
        info=PerformanceInfo()
        info.size=ctypes.sizeof(info)
        if not perf(ctypes.byref(info),info.size):
            raise ctypes.WinError(ctypes.get_last_error())
        def mib(pages):
            return pages * info.page_size // MIB
        return [(time.monotonic_ns()-start)//1_000_000,mib(info.total),mib(info.limit),
                mib(info.available),shutil.disk_usage(drive).free//MIB]
    return sample


def summarize(rows):
    if not rows or any(len(r)!=len(FIELDS) or any(type(n) is not int or n<0 for n in r) for r in rows):
        raise ValueError("Missing or invalid system sample")
    if any(b[0]<a[0] for a,b in zip(rows,rows[1:])):
        raise ValueError("Sample order changed")
    first=rows[0]
    low=min(rows,key=lambda r:r[4])
    return dict(samples=len(rows),elapsed_ms=rows[-1][0]-first[0],
                minimum_commit_headroom_mib=min(r[2]-r[1] for r in rows),
                peak_committed_mib=max(r[1] for r in rows),
                minimum_available_mib=min(r[3]for r in rows),
                minimum_free_disk_mib=low[4],
                largest_disk_drop_mib=first[4]-low[4],
                commit_limit_growth_at_low_disk_mib=low[2]-first[2])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds",type=int,default=0,choices=None,help="0 for a snapshot, up to 1800 for observation")
    parser.add_argument("--out", type=Path, help="Unused JSON filename. Defaults to printing only.")
    args=parser.parse_args()
    if not 0<=args.seconds<=1800 or (args.out and (args.out.exists() or not args.out.parent.is_dir())):
        parser.error("Use 0 to 1800 seconds and a new output file")
    sample=windows_reader()
    rows=[]
    try:
        while True:
            rows.append(sample())
            now=rows[-1]
            print(f"{now[0]/1000:6.1f}s    Commit headroom {now[2]-now[1]:6} MiB    "
                  f"Available physical {now[3]:6} MiB    Free system drive {now[4]:6} MiB",flush=True)
            if now[0]>=args.seconds*1000:
                break
            time.sleep(1)
    except KeyboardInterrupt:
        if not rows:
            raise
    result=dict(fields=FIELDS,series=rows,summary=summarize(rows))
    if args.out:
        with args.out.open("x",encoding="utf-8") as dest:
            json.dump(result,dest,indent=2)
    if len(rows)>1:
        print(json.dumps(result["summary"],indent=2))


if __name__=="__main__":
    try:
        main()
    except OSError as exc:
        sys.exit(str(exc))
