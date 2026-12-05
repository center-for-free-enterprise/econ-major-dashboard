"""UTEP: move spec/vintage.json one year on (both the 1-year and the 5-year file; the pairing rule).

Used by data-check with vintage = next. The publish job commits the shifted file with the new bundle, so the repo
always records the vintage that is live.
"""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "spec" / "vintage.json"
c = json.loads(P.read_text())
old = (c["acs1"], tuple(c["acs5"]))
c["acs1"] += 1
c["acs5"] = [y + 1 for y in c["acs5"]]
P.write_text(json.dumps(c, indent=1) + "\n")
print(f"Vintage moved from ACS {old[0]} / {old[1][0]}-{old[1][1]} to ACS {c['acs1']} / {c['acs5'][0]}-{c['acs5'][1]}")
