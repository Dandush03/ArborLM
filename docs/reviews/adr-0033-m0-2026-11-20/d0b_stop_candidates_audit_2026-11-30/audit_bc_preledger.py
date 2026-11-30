"""Information only: uv cache entries born before 2026-11-15 whose wheel link names a (package, version) pinned by this repository
(uv.lock, committed requirement/constraint files, committed --with strings, M0's files). Apparent bytes of regular files. Read-only.
Run: python3 -I audit_bc_preledger.py <out_bc_packages.json>
"""
import json
import os
import re
import stat
import sys
from pathlib import Path

d = json.load(open(sys.argv[1]))
ARCH = Path.home() / ".cache/uv/archive-v0"
pins = d["pins"]


def norm(n):
    return re.sub(r"[-_.]+", "-", n).lower()


tied, untied_n = [], 0
for r in d["entries"]:
    if r["side"] != "before":
        continue
    keys = set()
    for l in r["links"]:
        parts = l["link"].split("/")
        if parts[0] == "wheels-v6" and len(parts) >= 4:
            keys.add(f"{norm(parts[-2])}=={parts[-1].split('-')[0]}")
    hit = sorted(k for k in keys if k in pins)
    if not hit:
        untied_n += 1
        continue
    total = 0
    for dp, dn, fn in os.walk(ARCH / r["entry"]):
        for n in fn:
            s = os.lstat(Path(dp, n))
            if stat.S_ISREG(s.st_mode):
                total += s.st_size
    tied.append((r["birth_utc"], total, hit, sorted({s.split(" blob")[0] for k in hit for s in pins[k]})))
for b, t, h, s in sorted(tied):
    print(f"  {b} {t:>13,d} {','.join(h)} | {'; '.join(s)[:120]}")
print(f"pre-ledger entries tied to this repository's pins: {len(tied)}, {sum(t for _, t, _, _ in tied):,d} apparent bytes; not tied: {untied_n} entries")
