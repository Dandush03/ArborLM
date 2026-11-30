"""Auditor's check of the twelve P10-I-S6 parent files: each .pt's stored digest, seeds and steps against parents_record.json.

Loads with torch.load(weights_only=True) only (no arborlm import). Read-only.
Run: <venv python> -I audit_a_parents.py <repo_root>
"""
import json
import sys
from pathlib import Path

import torch

d = Path(sys.argv[1]) / "data/p10i-s6/parents"
rec = json.loads((d / "parents_record.json").read_text())
ok_all = True
for grp, n in (("registered", 9), ("calibration", 3)):
    for p in range(n):
        name = f"{grp}{p:02d}"
        st = torch.load(d / f"{name}.pt", weights_only=True, map_location="cpu")
        r = rec[grp][name]
        keys = sorted(st.keys())
        nparams = sum(int(t.numel()) for t in st["backbone"].values())
        ok = st["digest"] == r["digest"] and st["backbone_seed"] == r["backbone_seed"] and st["order_seed"] == r["order_seed"]
        ok_all &= ok
        print(name, "keys", keys, "steps", st.get("steps"), "params", nparams, "digest_match", st["digest"] == r["digest"],
              "seeds_match", st["backbone_seed"] == r["backbone_seed"] and st["order_seed"] == r["order_seed"])
print("ALL_MATCH", ok_all)
