"""UTEP fork: the local-panel areas (scripts/local_areas.py) on a small synthetic tract -> PUMA file.

Run from the repo root:  python3 -m pytest tests/test_local_areas.py
"""
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_acs5_panels  # noqa: E402,F401  (the full build imports the module: it must not need Florida)
import local_areas as LA  # noqa: E402

# Texas: PUMA 00101 and 00102 wholly in El Paso County (141); 00103 straddles 141 and 229; 00200 elsewhere.
# New Mexico: 00500 wholly in Dona Ana (013); 00600 elsewhere. Florida rows must be ignored.
TRACT = pd.DataFrame([
    ("48", "141", "00101"), ("48", "141", "00101"), ("48", "141", "00102"),
    ("48", "141", "00103"), ("48", "229", "00103"), ("48", "201", "00200"),
    ("35", "013", "00500"), ("35", "001", "00600"),
    ("12", "086", "00101"),
], columns=["STATEFP", "COUNTYFP", "PUMA5CE"])

DF = pd.DataFrame({
    "STATE": ["48", "48", "48", "48", "35", "35", "12"],
    "PUMA":  ["00101", "00102", "00103", "00200", "00500", "00600", "00101"],
})


class LocalAreas(unittest.TestCase):

    def setUp(self):
        self.la = LA.local_areas(DF, TRACT)

    def test_puma_lists(self):
        p = self.la["pumas"]
        self.assertEqual(p["el_paso_pumas"], ["00101", "00102"])
        self.assertEqual(p["el_paso_straddling_pumas"], ["00103"])
        self.assertEqual(p["dona_ana_pumas"], ["00500"])

    def test_masks(self):
        a, d = self.la["areas"], self.la["diagnostic"]
        self.assertEqual(list(a), ["texas", "el_paso"])
        self.assertEqual(a["texas"].tolist(), [True, True, True, True, False, False, False])
        # Florida PUMA 00101 has the same code as an El Paso PUMA: the state test keeps it out
        self.assertEqual(a["el_paso"].tolist(), [True, True, False, False, False, False, False])
        self.assertEqual(d["paso_del_norte"].tolist(), [True, True, False, False, True, False, False])

    def test_no_texas_fails(self):
        la = LA.local_areas(DF[DF.STATE != "48"].reset_index(drop=True), TRACT)
        with self.assertRaises(ValueError):
            LA.assert_present(la)

    def test_no_el_paso_puma_fails(self):
        with self.assertRaises(ValueError):
            LA.local_areas(DF, TRACT[TRACT.COUNTYFP != "141"])

    def test_no_florida_left(self):
        src = (ROOT / "scripts" / "build_acs5_panels.py").read_text().lower()
        self.assertNotIn("florida", src)
        self.assertNotIn('"12"', src)


if __name__ == "__main__":
    unittest.main()
