"""ADR-0037 draft 2: the robustness figure (one cluster in G carries the deficit) at the items per
cluster the P11 run can score.  Uses the drafter's robustness_sim_v2.run (draft 1) with its
module constant M set to 50, 100 and 300; d = 0.20 as there.  Serial; synthetic; nothing measured.
Usage: python d2_robust_items.py > d2_robust_items.out.txt
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robustness_sim_v2 as R  # noqa: E402

print("ADR-0037 draft 2 -- d2_robust_items.py -- synthetic data, nothing measured")
print("False HOLDS at the boundary / false AHEAD at zero, FIVE-SEED rule, shape one_cluster (one-cell rule in brackets, HOLDS)")
for m in (50.0, 100.0, 300.0):
    R.M = m
    for tau in (0.05, 0.10):
        row = f"m {m:<5.0f} tau {tau:.2f}: "
        for G in (8, 13, 20, 40):
            r = R.run(("one_cluster", tau, G))
            row += f"G={G}: {r['five_seed_holds']:.3f} / {r['five_seed_ahead']:.3f} ({r['one_cell_holds']:.3f})   "
        print(row, flush=True)
