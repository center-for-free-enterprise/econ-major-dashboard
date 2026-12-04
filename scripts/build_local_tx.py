"""UTEP fork: quick rebuild of the local panel (Texas and El Paso County) only.

The full build (scripts/build_acs5_panels.py) already computes this panel from the national file. This script
recomputes just the local panel, with the same local() function and the same areas (scripts/local_areas.py),
from the 2020-24 5-year PUMS state files for Texas (48) and New Mexico (35): ~0.4 GB instead of ~2.9 GB.
Use it after a change to the local-panel rules; the numbers match the full build's.

Run from the repo root after the inputs are in raw/ (see .github/workflows/local-build.yml):
    python3 scripts/build_local_tx.py
Writes a new bundle = the live bundle with local.json and codes.json replaced, points data/current.json at it,
appends to data/history.json, and writes output/checks/local-tx-diagnostics.json plus a markdown summary on stdout.
"""
import hashlib
import json
import shutil
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_acs5_panels import ECON, WCOLS, dump, local, sha  # noqa: E402  (one rule set for the local panel)
from build_rank_panel import major_map  # noqa: E402
from local_areas import AREA_LABELS, assert_present, local_areas  # noqa: E402
from vintage import V  # noqa: E402

REPS = [f"PWGTP{i}" for i in range(1, 81)]
COLS = ["SERIALNO", "SPORDER", "STATE", "PUMA", "ADJINC", "AGEP", "SCHL", "SCH", "ESR", "WKHP", "WKWN",
        "WAGP", "PERNP", "FOD1P", "OCCP", "PWGTP"] + REPS
DTYPES = {"SERIALNO": str, "OCCP": str, "FOD1P": "Int64", "PUMA": str, "STATE": str}
STATES = {"48": "tx", "35": "nm"}
SETTINGS = [(g, f) for g in (False, True) for f in (True, False)]


def state_zip(st):
    return ROOT / "raw" / V.acs5_id / f"csv_p{STATES[st]}.zip"


def read_state(st):
    """BA+ ages 22-65 from one state file (the extract_acs5.py filter)."""
    z = zipfile.ZipFile(state_zip(st))
    name = next(n for n in z.namelist() if n.startswith("psam_p") and n.endswith(".csv"))
    parts = []
    with z.open(name) as fh:
        for chunk in pd.read_csv(fh, usecols=COLS, chunksize=500_000, dtype=DTYPES):
            parts.append(chunk[(chunk.SCHL >= 21) & chunk.AGEP.between(22, 65)])
    df = pd.concat(parts, ignore_index=True)
    df["STATE"] = df.STATE.str.zfill(2)
    df["PUMA"] = df.PUMA.str.zfill(5)
    return df


def econ_summary(loc):
    """Per setting and area: economics n / hidden / reason, all-majors n, majors shown."""
    out = {}
    for k, areas in loc.items():
        for a, x in areas.items():
            shown = sum(1 for m, r in x["by_major"].items() if m != ECON and not r["major"]["hidden"])
            out[f"{k}|{a}"] = {"econ_n": x["economics"]["n"], "econ_hidden": x["economics"]["hidden"],
                               "econ_reason": x["economics"].get("reason", ""), "econ_median": x["economics"].get("median"),
                               "all_n": x["all"]["n"], "majors_shown": shown, "econ_vs_all": x["econ_vs_all"].get("label")}
    return out


def main():
    t0 = time.time()
    df = pd.concat([read_state(st) for st in STATES], ignore_index=True)
    df = df.sort_values(["SERIALNO", "SPORDER"], kind="mergesort").reset_index(drop=True)
    for c in WCOLS:
        df[c] = df[c].astype("int32")
    m73, majors = major_map()
    df["g"] = df.FOD1P.map(lambda c: m73.get(int(c)) if pd.notna(c) else None)
    adj = df.ADJINC.to_numpy(float) / 1e6
    df["pay_wagp"] = df.WAGP.to_numpy(float) * adj
    df["pay_pernp"] = df.PERNP.to_numpy(float) * adj
    print(f"read {len(df):,} BA+ records (TX + NM), {time.time() - t0:.0f} s", flush=True)

    tract = pd.read_csv(V.tract_puma, dtype=str, encoding="utf-8-sig")
    la = local_areas(df, tract)
    assert_present(la)
    areas, P = la["areas"], la["pumas"]
    ep, ep_straddle, da, da_straddle = (P["el_paso_pumas"], P["el_paso_straddling_pumas"],
                                        P["dona_ana_pumas"], P["dona_ana_straddling_pumas"])

    loc = {}
    for grad, ft in SETTINGS:
        loc[f"grad={int(grad)}|fulltime={int(ft)}"] = local(df, majors, areas, grad, ft, (25, 54), True, "pay_wagp")
    print(f"local panel: {time.time() - t0:.0f} s", flush=True)
    pdn = {}
    for grad, ft in SETTINGS:
        pdn[f"grad={int(grad)}|fulltime={int(ft)}"] = local(df, majors, la["diagnostic"],
                                                            grad, ft, (25, 54), True, "pay_wagp")

    diag = {"el_paso_pumas": ep, "el_paso_straddling_pumas": ep_straddle,
            "dona_ana_pumas": da, "dona_ana_straddling_pumas": da_straddle,
            "summary": econ_summary(loc), "paso_del_norte_summary": econ_summary(pdn)}
    (ROOT / "output" / "checks" / "local-tx-diagnostics.json").write_text(dump(diag))

    # New bundle = live bundle with local.json and codes.json replaced (nothing else is recomputed)
    data = ROOT / "data"
    cur = json.loads((data / "current.json").read_text())
    live = data / "bundles" / cur["bundle"]
    codes = json.loads((live / "codes.json").read_text())
    codes["local_areas"] = AREA_LABELS
    codes["el_paso_pumas"] = ep
    files = {f.name: f.read_bytes() for f in sorted(live.glob("*.json")) if f.name != "manifest.json"}
    files["local.json"] = dump(loc).encode()
    files["codes.json"] = dump(codes).encode()
    datahash = hashlib.sha256("".join(f"{k}:{hashlib.sha256(v).hexdigest()}\n" for k, v in sorted(files.items()))
                              .encode()).hexdigest()[:6]
    base = cur["bundle"].rsplit("-", 1)[0] if cur["bundle"].count("-") > 3 else cur["bundle"]
    bid = f"{base}-tx{datahash}"
    out = data / "bundles" / bid
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for name, b in files.items():
        (out / name).write_bytes(b)
    manifest = json.loads((live / "manifest.json").read_text())
    manifest["bundle"] = bid
    manifest["local_build"] = {
        "built_from": cur["bundle"], "script": "scripts/build_local_tx.py",
        "script_sha256": sha(ROOT / "scripts" / "build_local_tx.py"),
        "sources": {str(state_zip(st).relative_to(ROOT)): sha(state_zip(st)) for st in STATES},
        "tract_puma": sha(V.tract_puma), "areas": AREA_LABELS, "el_paso_pumas": ep,
        "rule": "PUMAs fully inside El Paso County (48141); spec/acs5-panels.yaml local rules otherwise"}
    manifest["gates"]["el_paso_pumas"] = len(ep)
    manifest["files"] = {f.name: sha(f) for f in sorted(out.glob("*.json")) if f.name != "manifest.json"}
    (out / "manifest.json").write_text(dump(manifest))

    (data / "current.json").write_text(dump({"bundle": bid, "previous": cur["bundle"]}))
    hist_p = data / "history.json"
    hist = json.loads(hist_p.read_text()) if hist_p.exists() else []
    hist.append({"action": "publish", "kind": "local-tx", "bundle": bid, "previous": cur["bundle"],
                 "time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
    hist_p.write_text(dump(hist))

    # Markdown summary (for the Actions step summary)
    print(f"\n### Local panel (Texas, El Paso): bundle `{bid}`\n")
    print(f"El Paso PUMAs fully inside the county: {', '.join(ep)} ({len(ep)}); straddling: {ep_straddle or 'none'}  ")
    print(f"Dona Ana PUMAs: {', '.join(da)}; straddling: {da_straddle or 'none'}\n")
    print("| setting | area | econ n | econ median | econ hidden (reason) | all n | majors shown | econ vs all |")
    print("|---|---|---|---|---|---|---|---|")
    for summ in (diag["summary"], diag["paso_del_norte_summary"]):
        for key, s in summ.items():
            k, a = key.rsplit("|", 1)
            med = f"${s['econ_median']:,.0f}" if s["econ_median"] else ""
            print(f"| {k} | {a} | {s['econ_n']} | {med} | {s['econ_hidden']} {('(' + s['econ_reason'] + ')') if s['econ_reason'] else ''}"
                  f" | {s['all_n']} | {s['majors_shown']}/72 | {s['econ_vs_all']} |")
    print(f"\n{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
