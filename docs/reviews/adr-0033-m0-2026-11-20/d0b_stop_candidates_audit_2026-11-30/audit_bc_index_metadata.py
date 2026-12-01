"""Index-metadata traffic in the uv cache (names, sizes, mtimes only): files under simple-v25/, wheels-v6/**.http|.msgpack, sdists-v9,
and the cache-root .tmp* directories, by side of 2026-11-15 (UTC, by mtime). For each package directory under simple-v25 whose name is
pinned by this repository the bytes are reported; other names are counted only. Read-only.
Run: python3 -I audit_bc_index_metadata.py <out_bc_packages.json>
"""
import datetime as dt
import json
import os
import re
import stat
import sys
from collections import defaultdict
from pathlib import Path

d = json.load(open(sys.argv[1]))
pinned_names = {k.split("==")[0] for k in d["pins"]}
C = Path.home() / ".cache/uv"
T15 = dt.datetime(2026, 11, 15, tzinfo=dt.timezone.utc).timestamp()
T16 = dt.datetime(2026, 11, 16, tzinfo=dt.timezone.utc).timestamp()


def side(t):
    return "before" if t < T15 else ("on" if t < T16 else "after")


for top in ["simple-v25", "wheels-v6", "sdists-v9"] + sorted(p.name for p in C.iterdir() if p.name.startswith(".tmp")):
    agg = defaultdict(lambda: [0, 0])
    tied = defaultdict(lambda: [0, 0])
    for dp, dn, fn in os.walk(C / top):
        for n in fn:
            p = Path(dp, n)
            s = os.lstat(p)
            if not stat.S_ISREG(s.st_mode):
                continue
            k = side(s.st_mtime)
            agg[k][0] += 1
            agg[k][1] += s.st_size
            if top == "simple-v25":
                pkg = re.sub(r"\.(rkyv|msgpack|lock)$", "", n).lower()
                if pkg in pinned_names:
                    tied[k][0] += 1
                    tied[k][1] += s.st_size
    print(top, {k: f"{v[0]} files, {v[1]:,d} B" for k, v in sorted(agg.items())},
          ("| names pinned by this repo: " + str({k: f"{v[0]} files, {v[1]:,d} B" for k, v in sorted(tied.items())})) if top == "simple-v25" else "")
