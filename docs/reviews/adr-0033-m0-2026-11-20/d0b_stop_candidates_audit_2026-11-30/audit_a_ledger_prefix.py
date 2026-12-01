"""Is data/p10i-shared/panel_ledger.json.before-p10is2-20261118T105652Z a pre-image of the live panel ledger? Prints only booleans and source labels.
Run: python3 -I audit_a_ledger_prefix.py <repo_root>
"""
import json
import sys
from pathlib import Path

d = Path(sys.argv[1]) / "data/p10i-shared"
a = json.loads((d / "panel_ledger.json").read_text())
b = json.loads((d / "panel_ledger.json.before-p10is2-20261118T105652Z").read_text())
print("format current / backup:", a.get("format"), "/", b.get("format"))
print("windows current / backup:", len(a["windows"]), "/", len(b["windows"]))
print("backup windows == current windows[:len(backup)]:", b["windows"] == a["windows"][: len(b["windows"])])
print("sources in backup:", sorted({w["source"] for w in b["windows"]}))
print("sources in current:", sorted({w["source"] for w in a["windows"]}))
