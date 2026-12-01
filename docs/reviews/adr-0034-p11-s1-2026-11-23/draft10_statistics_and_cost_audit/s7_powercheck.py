"""Part 1 check: simulated power of the registered P11 rule (estimated SE on min(4, G-1) df, every-cell conditions, mu)
at the leads the normal approximation says give power 0.8; normal cluster effects, d = 0.20 (gain) and d = 0.03/0.10 (retention).
Auditor's own code. Usage: python s7_powercheck.py <out.jsonl>"""
import json
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import simcore_v4 as sc  # noqa: E402

rows = []
# (label, lpc, n, tau, lead) from s2_power_v2 'bound alone' / 'with mu' figures
for lab, G, tau, lead in [("P-in G=4", 4, 0.05, 0.0906), ("P-in G=4", 4, 0.10, 0.1653), ("P-in G=8", 8, 0.05, 0.0659), ("P-in G=8", 8, 0.10, 0.1124),
                          ("P-in G=13", 13, 0.05, 0.0572), ("P-in G=13", 13, 0.10, 0.0915), ("P-in G=13", 13, 0.02, 0.0430), ("P-in G=8", 8, 0.02, 0.0449)]:
    r = sc.simulate(lpc=[1] * G, n_items=1500, dist="normal", tau=tau, d_profile=(0.20,), target=lead, reps=20000, seed=777 + G + int(tau * 1000))
    rows.append({"reading": "AHEAD", "label": lab, "tau": tau, "true_lead": lead, "normal_approx_power": 0.8, "sim_AHEAD": r["p11_AHEAD"], "sim_bound_lower_above_0": r["p11_bound_lower_above_0"]})
# retention HOLDS at no true change on a private part, normal approximation figures from s2_power_v2
for G, tau, d, approx in [(13, 0.02, 0.03, 0.8248), (8, 0.02, 0.03, 0.7472), (4, 0.02, 0.03, 0.4929), (13, 0.0, 0.03, 0.944), (8, 0.0, 0.10, 0.7603), (13, 0.05, 0.10, 0.34)]:
    r = sc.simulate(lpc=[1] * G, n_items=1500, dist="normal", tau=tau, d_profile=(d,), target=0.0, reps=20000, seed=999 + G + int(tau * 1000) + int(d * 100))
    rows.append({"reading": "HOLDS at true 0", "G": G, "tau": tau, "d": d, "normal_approx_power": approx, "sim_HOLDS": r["p11_HOLDS"], "sim_bound_only": r["p11_bound_lower_above_minus_margin"]})
with open(sys.argv[1], "w") as f:
    for x in rows:
        f.write(json.dumps(x) + "\n")
        print(x)
