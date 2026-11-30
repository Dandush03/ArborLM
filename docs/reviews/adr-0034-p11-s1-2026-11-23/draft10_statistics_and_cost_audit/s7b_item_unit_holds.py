"""Item-unit retention HOLDS power at no true change with the every-cell condition (public parts; 300 clusters of 5 items
approximate an item-unit part; t on 4 df as section 9.1). Auditor's own code."""
import json
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import simcore_v4 as sc  # noqa: E402

out = []
for d in (0.03, 0.05, 0.10, 0.15):
    for sig in (0.015, 0.03):
        r = sc.simulate(lpc=[1] * 300, n_items=1500, dist="normal", tau=0.0, d_profile=(d,), target=0.0, reps=20000, sigma_seed=sig, seed=5150 + int(d * 1000) + int(sig * 1000))
        x = {"d": d, "sigma_seed": sig, "HOLDS_with_every_cell": r["p11_HOLDS"], "bound_only": r["p11_bound_lower_above_minus_margin"]}
        out.append(x)
        print(x, flush=True)
json.dump(out, open(sys.argv[1], "w"), indent=1)
