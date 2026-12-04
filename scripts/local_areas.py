"""UTEP fork: the areas of the local panel, defined once.

Used by the full build (scripts/build_acs5_panels.py, national 5-year file) and by the quick local-only rebuild
(scripts/build_local_tx.py, Texas and New Mexico state files), so both always compute the same areas.

Shown on the page:
  texas   : STATE == 48
  el_paso : STATE == 48 and PUMA fully inside El Paso County (48141), read from the 2020 tract -> PUMA file
            (a PUMA counts only if every one of its tracts lies in the county). The page shows only El Paso's
            all-majors figure; by-major cells are kept in the bundle but are too small to report.
Diagnostic only (output/checks, never shown):
  paso_del_norte : the El Paso PUMAs plus PUMAs fully inside Dona Ana County, NM (35013)
"""
import numpy as np

TEXAS = "48"
EL_PASO = (TEXAS, {"141"})
DONA_ANA = ("35", {"013"})
AREA_LABELS = {"texas": "Living in Texas", "el_paso": "Living in El Paso"}   # same label as the live bundle


def pumas_inside(tract, state, counties):
    """PUMAs of `state` whose tracts all lie in `counties`, and the PUMAs that straddle the county line."""
    s = tract[tract.STATEFP == state]
    sets = s.groupby("PUMA5CE").COUNTYFP.apply(set)
    inside = sorted(p for p, cs in sets.items() if cs <= counties)
    straddle = sorted(p for p, cs in sets.items() if cs & counties and not cs <= counties)
    return inside, straddle


def local_areas(df, tract):
    """Row masks for the shown areas, the diagnostic area, and the PUMA lists behind them.

    df needs STATE (2-digit string) and PUMA (5-digit string); tract is the 2020 tract -> PUMA file read as str."""
    ep, ep_straddle = pumas_inside(tract, *EL_PASO)
    da, da_straddle = pumas_inside(tract, *DONA_ANA)
    if not ep:
        raise ValueError("no PUMA lies fully inside El Paso County: check the tract -> PUMA file")
    state = df.STATE.to_numpy()
    in_tx = state == TEXAS
    in_ep = in_tx & df.PUMA.isin(ep).to_numpy()
    in_da = (state == DONA_ANA[0]) & df.PUMA.isin(da).to_numpy()
    return {
        "areas": {"texas": in_tx, "el_paso": in_ep},
        "diagnostic": {"paso_del_norte": in_ep | in_da},
        "pumas": {"el_paso_pumas": ep, "el_paso_straddling_pumas": ep_straddle,
                  "dona_ana_pumas": da, "dona_ana_straddling_pumas": da_straddle},
    }


def assert_present(masks):
    """Fail early if an area has no records (for example a file without Texas)."""
    empty = [a for a, m in masks["areas"].items() if not np.any(m)]
    if empty:
        raise ValueError(f"no records for local area(s) {empty}: the input must include Texas")
