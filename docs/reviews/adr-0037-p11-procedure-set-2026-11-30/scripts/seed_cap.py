"""ADR-0037 draft 1: the ceiling that five training seeds put on a non-inferiority
reading, whatever the number of items or clusters.  Exact; standard library only.

With unlimited items and clusters the five-seed rule of ADR-0034 section 9.1
reduces to D_r = s_r ~ N(0, sigma^2) (true change 0), bound = s-bar - t(0.95,4) s_c / sqrt(5).
  bound alone:   P(noncentral t, 4 df, ncp = margin * sqrt(5) / sigma  >  t(0.95,4))
  every cell:    P(all five s_r > -margin) = Phi(margin / sigma)^5   (an upper limit on the joint event)
Usage: python seed_cap.py > seed_cap.out.txt
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sizing_exact import nct_sf, phi, t_ppf  # noqa: E402

t4 = t_ppf(0.95, 4)
print("margin  sigma    bound_alone  every_cell_limit   (target for a five-test conjunction: 0.956; single test: 0.80)")
for margin in (0.03, 0.05):
    for sigma in (0.005, 0.0075, 0.010, 0.015, 0.0212, 0.03):
        b = nct_sf(t4, 4, margin * math.sqrt(5) / sigma)
        e = phi(margin / sigma) ** 5
        print(f"{margin:<6.2f}  {sigma:<7.4f}  {b:<11.4f}  {e:<8.4f}")
print("\nSeeds needed for the bound alone to reach 0.956 at margin 0.03 with unlimited items and clusters (t on n - 1):")
for sigma in (0.015, 0.0212, 0.03):
    for n in range(3, 200):
        if nct_sf(t_ppf(0.95, n - 1), n - 1, 0.03 * math.sqrt(n) / sigma) >= 0.956:
            print(f"  sigma {sigma}: {n} seeds (and every one of the {n} cells above -0.03 then has probability {phi(0.03 / sigma) ** n:.3f})")
            break
