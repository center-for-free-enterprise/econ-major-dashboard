# UTEP fork: Texas

This fork of [bryanpcutsinger/econ-major-dashboard](https://github.com/bryanpcutsinger/econ-major-dashboard),
adapted with the author's permission, is maintained by the Center for Free Enterprise (C4FE), Woody L. Hunt College of
Business, UTEP. What changed:

- **Local panel:** Texas and El Paso County (PUMAs fully inside county 48141) replace Florida and South Florida.
  Built by `scripts/build_local_tx.py`, which reuses `local()` from `build_acs5_panels.py` unchanged, on the Texas and
  New Mexico 5-year PUMS state files. Run it with the **local-build** workflow (Actions tab, manual). It writes a new
  bundle (the live bundle with `local.json` and `codes.json` replaced) and points `data/current.json` at it.
  `output/checks/local-tx-diagnostics.json` also reports a Paso del Norte area (El Paso + Dona Ana County, NM)
  as a fallback; it is not shown on the page.
- **Page shows Texas only:** El Paso samples by major are too small (at most 7 of 73 majors reportable; economics never),
  so the page shows the Texas card plus an El Paso County all-majors reference figure. The bundle still holds the
  El Paso by-major cells. The local panel opens on bachelor's only, full-time, like the national pay ranks.
- **Wording:** economics stays the subject of every comparison, but verdicts state a direction (higher / similar /
  lower) instead of better / about the same / worse. The data labels and the 90% margin-of-error test are unchanged
  (`verdictText()` in `site/app.js`).
- **Root redirect and 404:** `index.html` at the repo root sends visitors to `site/`; `404.html` is a branded not-found page.
- **Branding:** UTEP 2026 Visual Brand Guide colors and fonts (Inter / Inter Tight).
- **Unchanged:** every national panel (side by side, lifetime, same job, rank, cause) uses the upstream bundle as published.

Note: a full rebuild with the upstream `data-check` workflow still produces the Florida local panel; run
**local-build** after it. `data-check` is manual-only here; do not arm its monthly schedule (commented out upstream)
without adding a local-build step, or the Florida panel will return automatically.

---

# Explore your major, next to economics

A self-updating dashboard for ECO 2023 (Principles of Microeconomics, FAU): how a
student's intended major compares with economics and with all majors, using Census
American Community Survey (ACS) microdata. "Our calculations from the ACS, following
[source]'s method": the NY Fed's *Labor Market for Recent College Graduates* and
Holian and Chiu (2026).

**Status (October 2026):** live on GitHub Pages; bundle `2024-1yr_2020-24-5yr_6f8bddb5-880490` (2026-10-26 rank fixes, ledger E43); the page (`site/`) is in testing (iPhone check open). Next: step 11 (scheduler, probe, heartbeat).
Not yet in the course. The page reads `data/current.json` and the bundle it names; `spec/` holds every
rule, `spec/exception-ledger.md` every judgment call. Only aggregate numbers are published.

## Layout

- `scripts/` — `freeze_benchmarks.py` (download + hash benchmark files),
  `extract_hc_tables.py` (Holian and Chiu Tables 1–3 from the PDF),
  `build_major73.py` (degree codes → the NY Fed's 73 majors), `pilot_florida.py`.
- `spec/` — `benchmarks.yaml` (every sample rule with its source), `rate-grid.yaml`
  (variants declared before any national data), `exception-ledger.md`, `major73.csv`.
- `site/` — the page (`index.html`, `#panel=compare|samejob|cause|rank|local`).
- `data/` — published bundles and `current.json`.
- `output/` — aggregate results only.
- `raw/` — downloaded files. **Gitignored: no microdata is ever committed or published.**

The project plan lives in the instructor's private course repo.
