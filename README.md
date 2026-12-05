# UTEP version: Texas

Started from [bryanpcutsinger/econ-major-dashboard](https://github.com/bryanpcutsinger/econ-major-dashboard),
adapted with the author's permission, and maintained independently by the Center for Free Enterprise (C4FE),
Woody L. Hunt College of Business, UTEP. It does not pull from or depend on the original repository. What changed:

- **Local panel:** Texas and El Paso County (PUMAs fully inside county 48141) replace Florida and South Florida.
  The areas are defined once, in `scripts/local_areas.py`, and used by both builds:
  - the **full build** (`scripts/build_acs5_panels.py`, national 5-year file, via `data-check`) computes the Texas
    panel along with every other 5-year panel; nothing in the build refers to Florida;
  - the **quick rebuild** (`scripts/build_local_tx.py`, Texas and New Mexico state files, ~0.4 GB, via the manual
    **local-build** workflow) recomputes only `local.json` and `codes.json` on top of the live bundle.
  Gate H4 (`H4_local_pumas`) holds a bundle whose El Paso PUMA list changed. A Paso del Norte area
  (El Paso + Dona Ana County, NM) is computed as a diagnostic only.
- **Page shows Texas only:** El Paso samples by major are too small (at most 7 of 73 majors reportable; economics never),
  so the page shows the Texas card plus an El Paso County all-majors reference figure. The bundle still holds the
  El Paso by-major cells. The local panel opens on bachelor's only, full-time, like the national pay ranks.
- **Wording:** economics stays the subject of every comparison, but verdicts state a direction (higher / similar /
  lower) instead of better / about the same / worse. The data labels and the 90% margin-of-error test are unchanged
  (`verdictText()` in `site/app.js`).
- **Root redirect and 404:** `index.html` at the repo root sends visitors to `site/`; `404.html` is a branded not-found page.
- **Branding:** UTEP 2026 Visual Brand Guide colors and fonts (Inter / Inter Tight).
- **Publishing new data:** run `data-check` by hand (Actions tab). `build-only` builds and reports, publishing
  nothing; `publish` builds from zero, runs every hard gate against the live bundle, and commits to `main` only if
  all pass (a held run changes nothing and says which gate failed); `rollback` restores the bundle that was live
  before the last publish. Set `vintage` to `next` for new Census data: the run moves `spec/vintage.json` one year on,
  downloads the new files, records their checksums in `spec/inputs.json`, and commits both with the bundle. Run
  `build-only` with `next` first and read its report; the first new year may hold on gate H8 (data dictionary) until
  the baseline is updated by hand. A manual publish overrides the original course's term freeze (`spec/term.json`).
- **Visit counts:** GoatCounter (`site/index.html`), account code `c4fe-econ-major`; no cookies, no personal data.
  Links tagged `?utm_campaign=flyer` (or `slides`, `page`) show up as campaigns.
- **Data check:** `data-check` runs on the 3rd and 17th of each month in probe-only mode. It updates
  `data/last-checked.json` (the date in the footer; the page warns after 45 days without a check) and opens one GitHub
  issue when Census has new files (`pending`: some out; `new_vintage`: both the 1-year and 5-year files out) or may have
  revised them (`revision_suspect`). Building and publishing stay manual: run `data-check` in `build-only` mode and
  review its report. A workflow that publishes a full rebuild still has to be added before the first new vintage.
- **National panels** (side by side, lifetime, same job, rank, cause) follow the original methods; the bundle live
  as of December 2026 was built by the original project, and later bundles are built here.

The text below is the original project's README, kept for its method notes.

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
