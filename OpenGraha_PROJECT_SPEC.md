# OpenGraha — Project Specification

**Version:** 1.0 draft | **Status:** Ready for implementation, not yet implemented  
**Purpose:** Free, reproducible, automatically maintained planetary ephemeris dataset for developers, education and astrology software.  
**Code license:** MIT (proposed) | **Data license:** CC0 proposed, pending upstream rights review.

## 1. Instructions for Codex / Claude Code

Build this repository from the specification. Start with a working astronomical engine, tests and automation; do not start with a website. Inspect existing files before editing. Preserve user changes. Do not introduce Swiss Ephemeris, PySwissEph, paid APIs, a database, VPS, account credentials or a mandatory external service. Do not invent astronomical values, validation results, license permissions or successful workflow runs. Use real calculations. Document all assumptions and unresolved issues. Deliver working code, dependency lock, tests, README, schemas, license notices and GitHub Actions. Run tests locally where possible and report actual results; distinguish mocked tests from real kernel integration tests. Never push to a remote without the owner's authorization.

## 2. Goals and scope

- Public GitHub repository named `OpenGraha` (working name, owner may change it).
- Generate geocentric astronomical positions at every UTC quarter-hour, independent of the runner execution time.
- Automatically commit data once per hour through GitHub Actions; no human intervention during normal operation.
- Recover missing time slots after scheduler outages; prevent duplicate records.
- Provide JSON, JSON Lines and CSV for downstream applications.
- Provide tropical coordinates and, after validation, Lahiri sidereal coordinates and Vedic classifications.
- Support offline arbitrary-date calculations after initial ephemeris download.
- Keep astronomical observations/calculations separate from traditional astrological conventions. Do not claim astrology predicts real-world outcomes scientifically.
- No UI, horoscope generation, predictions, accounts, location-specific houses, paid APIs or database in MVP.

## 3. Architecture

```mermaid
flowchart TD
    A[GitHub Actions hourly schedule] --> B[Checkout default branch]
    B --> C[Install locked Python dependencies]
    C --> D[Restore verified JPL kernel cache]
    D --> E[Find missing UTC quarter-hour slots]
    E --> F[Skyfield astronomical engine]
    F --> G[Independent lunar node and sidereal modules]
    G --> H[Validate and stage JSON JSONL CSV]
    H --> I{Changes?}
    I -->|Yes| J[Bot commit and push]
    I -->|No| K[Exit successfully]
```

Python 3.12, Skyfield, NumPy, jplephem (transitive), pytest, JSON Schema validation, Ruff and GitHub Actions. Choose compatible exact dependency versions during implementation and lock them. Prefer standard library for serialization and CLI. Use JPL `de440s.bsp`; download from a verified upstream HTTPS URL and record SHA-256 and kernel coverage. Do not commit the large binary. No fallback to approximate planetary data on download or calculation failure.

## 4. Repository layout

```text
OpenGraha/
  .github/workflows/update-data.yml
  .github/workflows/ci.yml
  src/opengraha/
    __init__.py
    cli.py
    config.py
    ephemeris.py
    coordinates.py
    lunar_nodes.py
    ayanamsha.py
    vedic.py
    generator.py
    storage.py
    validation.py
  schemas/snapshot.schema.json
  schemas/record.schema.json
  tests/unit/
  tests/integration/
  tests/fixtures/
  data/latest.json
  data/manifest.json
  data/history/YYYY/MM.jsonl
  data/history/YYYY/MM.csv
  docs/METHODOLOGY.md
  docs/DATA_DICTIONARY.md
  docs/VALIDATION.md
  docs/OPERATIONS.md
  config.toml
  pyproject.toml
  requirements.lock
  .gitignore
  README.md
  LICENSE
  DATA_LICENSE.md
  THIRD_PARTY_NOTICES.md
  CONTRIBUTING.md
```

## 5. Celestial bodies and target identity

| ID | Traditional name | JPL target / representation |
|---|---|---|
| sun | Surya | Sun center (10) |
| moon | Chandra | Moon center (301) |
| mercury | Budha | Mercury center (199), verify availability |
| venus | Shukra | Venus center (299), verify availability |
| mars | Mangala | Mars barycenter (4), unless center kernel provided |
| jupiter | Guru | Jupiter barycenter (5) |
| saturn | Shani | Saturn barycenter (6) |
| rahu | Rahu | Independently calculated ascending lunar node |
| ketu | Ketu | Descending lunar node, opposite Rahu |
| uranus | — | Uranus barycenter (7) |
| neptune | — | Neptune barycenter (8) |
| pluto | — | Pluto system barycenter (9) |

Observer is Earth center (399), not Earth-Moon barycenter. Inspect actual kernel segments and verify target mappings. Record `target_id` and `target_representation` for every physical body. Never silently substitute a center for a barycenter. Pluto is a dwarf planet; Sun is a star; Moon is a satellite; nodes are mathematical points. Earth is the observer, not a zodiac target.

## 6. Astronomical methodology

Use Skyfield `earth.at(t).observe(target).apparent().frame_latlon(ecliptic_frame)` for apparent geocentric longitude, latitude and distance in the true ecliptic/equinox of date. Record this exact convention; longitude normalized to [0,360), latitude in [-90,90]. Compute apparent right ascension and declination using equator/equinox of date, document exact Skyfield API and epoch. Store RA in degrees. Store distance in AU. Use UTC input and Skyfield time-scale conversion; store TT Julian date explicitly as `jd_tt`, not ambiguous `julian_day`.

For longitudinal speed use a centered difference at t ± 5 minutes, with circular angular subtraction: `delta = ((lon_after - lon_before + 180) % 360) - 180`; divide by elapsed days. Verify convergence against smaller steps. Retrograde means negative longitudinal speed in the specified coordinate system; define a stationary tolerance (initial proposal 1e-5 deg/day, validate). Store tropical and sidereal speed separately if both are provided. Avoid rounding until serialization and classification. Document chosen precision (e.g. 8 decimal places for angles; digits are not accuracy claims).

### 6.1 Lunar nodes

Implement a geometric osculating node using simultaneous Earth-relative Moon position and velocity from the kernel. Transform the orbit normal into a clearly documented ecliptic-of-date orientation (use an instantaneous rotation of the inertial normal; do not introduce rotating-frame velocity terms). Compute `h = r × v`, `n = k × h` in that frame, and ascending longitude `atan2(n_y,n_x)` normalized to [0,360). Ketu = (Rahu + 180) mod 360. Label model `geometric_osculating`, not an exact match to any commercial true-node convention. Node distances and physical RA/declination may be null; latitude is zero by definition. Node speeds use same circular difference. A mean node may be added separately using an independently sourced published polynomial, with model and validity documented. Do not confuse Skyfield's lunar crossing event finder with instantaneous node longitude. Validate against independent references using equivalent conventions; verify ascending crossing orientation. Never silently replace true node with mean node.

### 6.2 Sidereal coordinates / Lahiri

Implement Lahiri only from a cited, independently licensed mathematical definition and consistent equinox/precession convention. Document reference epoch, zero point, time scale, precession/nutation treatment, validity interval and comparison fixtures. `sidereal_longitude = normalize(tropical_longitude - ayanamsha)` only when ayanamsha and tropical frame conventions match. No hard-coded 24-degree offset. Do not copy AGPL implementation code or restricted data. If exact Lahiri definition or validation is unresolved, publish tropical coordinates with null sidereal fields, `sidereal_status: unvalidated` and a clear release limitation. Do not market as Vedic-ready until accepted. Keep model version in metadata.

### 6.3 Vedic classifications (after sidereal validation)

Rashi index = floor(sidereal longitude / 30), 0..11. Names: Mesha, Vrishabha, Mithuna, Karka, Simha, Kanya, Tula, Vrishchika, Dhanu, Makara, Kumbha, Meena.

27 equal nakshatras, width 360/27 degrees; each has 4 padas, width 360/108 degrees. Index = floor(longitude / width); pada = floor((longitude mod width)/(width/4))+1. Use stable boundary handling and classify unrounded longitude. Names in order: Ashwini, Bharani, Krittika, Rohini, Mrigashira, Ardra, Punarvasu, Pushya, Ashlesha, Magha, Purva Phalguni, Uttara Phalguni, Hasta, Chitra, Swati, Vishakha, Anuradha, Jyeshtha, Mula, Purva Ashadha, Uttara Ashadha, Shravana, Dhanishta, Shatabhisha, Purva Bhadrapada, Uttara Bhadrapada, Revati. No Abhijit in the 27-part model. Test all boundaries. These are conventional classifications, not scientific predictions.

## 7. Dataset contract

Each JSONL line is one body at one timestamp. Unique key `(timestamp_utc, body_id)` within a dataset model version. Sort ascending by UTC timestamp, then stable body order. UTF-8, LF, finite JSON numbers only, explicit nulls for inapplicable or unvalidated values. CSV has the same columns, stable ordering and blank cells for nulls. `latest.json` is a complete snapshot with all 12 records at the newest completed grid slot; never mix timestamps. Use schema versioning and document any breaking changes. Do not mix different calculation models in historical files without versioning/migration.

Record fields:

| Field | Type / meaning |
|---|---|
| schema_version | string |
| model_version | string |
| timestamp_utc | RFC3339 UTC ending Z |
| jd_tt | number, TT Julian day |
| body_id | enum from section 5 |
| body_type | star/satellite/planet/dwarf_planet/lunar_node |
| target_id | integer or null |
| target_representation | center/barycenter/geometric_osculating |
| tropical_longitude_deg | number |
| ecliptic_latitude_deg | number |
| distance_au | number or null |
| ra_deg | number or null |
| declination_deg | number or null |
| tropical_speed_deg_day | number |
| tropical_motion | direct/retrograde/stationary |
| ayanamsha_model | string or null |
| ayanamsha_deg | number or null |
| sidereal_status | validated/unvalidated |
| sidereal_longitude_deg | number or null |
| sidereal_speed_deg_day | number or null |
| sidereal_motion | enum or null |
| rashi | string or null |
| nakshatra | string or null |
| pada | integer 1..4 or null |

Snapshot envelope: `schema_version`, `model_version`, `timestamp_utc`, `ephemeris` (kernel name, SHA256, source URL), `reference_frame`, `observer`, `records`. Manifest: dataset start, latest complete slot, interval minutes, file list with record counts and hashes, schema/model versions, kernel provenance, missing ranges if any. Avoid volatile generation-time values that cause unnecessary commits. Example schema snippets in README must be labeled illustrative, never represented as real results. Generate real examples using CLI.

Public raw endpoints after repository publication:

```text
https://raw.githubusercontent.com/<OWNER>/OpenGraha/main/data/latest.json
https://raw.githubusercontent.com/<OWNER>/OpenGraha/main/data/history/YYYY/MM.jsonl
https://raw.githubusercontent.com/<OWNER>/OpenGraha/main/data/history/YYYY/MM.csv
```

These are templates, not existing endpoints. GitHub raw CDN may cache responses; no SLA. Add GitHub Pages only in a later phase.

## 8. Scheduling, backfill and storage

Default cadence: every 15 minutes of astronomical time, hourly workflow at minute 15 UTC (`15 * * * *`). At 15 minutes past the hour calculate all missing grid times through `floor(now_utc / 15min)*15min`. Capture `now` once. No future slots. Initial start: explicit configurable UTC date, default first setup day at 00:00 UTC, persisted in manifest after initialization. Never infer start from an empty file repeatedly. Explicit historical generation supports separate ranges. Validate kernel coverage including speed sample offsets before starting.

Read existing records and find incomplete/missing slots; manifest is a hint, not sole authority. Detect corruption rather than silently hiding it. Recover partial slots deterministically, reject conflicting duplicates unless explicit repair flag. Use bounded batches (default maximum 7 days per run); process oldest gaps first, clearly report remaining backlog. Publish latest complete slot monotonically. Avoid gaps in advertised contiguous coverage; record separate latest complete vs contiguous-through timestamps if necessary. Generate monthly JSONL and CSV from identical records, sort deterministically, validate both, stage all outputs in temporary directory, then replace files. Multi-file publication is atomic at Git commit level, not at filesystem level; fail before commit on any validation error. Concurrent workflows must not write simultaneously. No force pushes. On push conflict fail safely and allow next run to recover. Never overwrite unrelated manual changes.

Expected scale: 96 slots/day × 12 bodies = 1,152 records/day; 420,480 records per 365-day year. At 500 bytes/JSONL row approximately 210 MB/year excluding CSV and Git history; actual schema may be larger. Monitor repo size; consider compressed annual release archives or separate dataset repo later, with documented migration. Do not rewrite public history automatically.

## 9. CLI contract

```bash
python -m pip install -e '.[dev]'
python -m opengraha calculate --at 2026-12-29T00:00:00Z
python -m opengraha sync --config config.toml
python -m opengraha backfill --from 2026-01-01T00:00:00Z --to 2026-01-02T00:00:00Z --output data/historical
python -m opengraha validate --data-dir data
python -m opengraha sync --dry-run
pytest -q
```

Implement commands and document actual usage. Backfill uses inclusive start, exclusive end and UTC grid alignment; reject ambiguous naive times, invalid dates, reversed ranges. Dry-run must not modify data or Git. Config includes data directory, cache directory, interval, start date, maximum batch, kernel path/URL/hash and model versions. Environment overrides documented. Logs report slots generated, repaired, skipped, remaining, source and errors. Nonzero exit on fatal errors.

## 10. GitHub Actions automation

Reference workflow below. At implementation, verify supported action versions and pin reviewed full commit SHAs for supply-chain protection; tags below are illustrative usable defaults, not a claim of latest versions. Populate lock file and CLI first. Cache only verified ephemeris data; never credentials. Commit only generated dataset files. Standard public runners are expected to incur no runner fee within GitHub terms. No personal access token required under normal repository permissions.

```yaml
name: Update planetary data
on:
  schedule:
    - cron: '15 * * * *'
  workflow_dispatch:
permissions:
  contents: write
concurrency:
  group: opengraha-data-writer
  cancel-in-progress: false
jobs:
  update:
    runs-on: ubuntu-latest
    timeout-minutes: 25
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - uses: actions/cache@v4
        with:
          path: .cache/opengraha
          key: opengraha-kernel-${{ runner.os }}-${{ hashFiles('config.toml') }}
      - name: Install locked dependencies
        run: |
          python -m pip install -r requirements.lock
          python -m pip install --no-deps -e .
      - name: Generate missing data
        run: python -m opengraha sync --config config.toml
      - name: Validate data
        run: python -m opengraha validate --data-dir data
      - name: Commit and push
        run: |
          git config user.name 'github-actions[bot]'
          git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
          git add -- data/
          if git diff --cached --quiet; then
            echo 'No dataset changes'
            exit 0
          fi
          git commit -m "data: update ephemeris $(date -u +'%Y-%m-%dT%H:%MZ')"
          git push
```

Use checkout default branch for scheduled/manual data publication; constrain manual runs to default branch in job condition. Configure checkout credentials for push; never print token. Separate PR CI workflow has `contents: read`, runs lint and tests and cannot publish. Enable Actions in repository settings; ensure contents-write token permission and branch rules allow bot pushes. If protection disallows direct pushes, owner must choose an appropriate automation branch or reviewed rules, not bypass protections secretly. Run manual workflow once after initial push. Check Actions logs and generated commit. Scheduled runs may be delayed or dropped; inactive public repos can have schedules disabled after 60 days. Backfill addresses gaps, but maintenance and occasional intervention remain possible. No fake personal contribution attribution.

## 11. Tests and validation

- Unit: angle wrapping including 359.9→0.1, retrograde sign, timezone conversion, quarter-hour alignment, month/year/leap-day boundaries, all zodiac/nakshatra/pada boundaries, null handling, Rahu–Ketu 180-degree separation, schema constraints.
- Integration: real kernel download/load and checksum verification; all target IDs; finite output; Sun and Moon distances within broad physical sanity bounds; deterministic repeat with same kernel/time/models; explicit out-of-coverage failure.
- Independent astronomy comparison: NASA JPL Horizons fixtures for several epochs, all physical targets using matching IDs, observer, apparent/astrometric choice, frame and time scale. Record query parameters, raw reference values, source, dates, residuals. Proposed initial longitude/latitude tolerance 0.01 degrees for matched conventions; investigate rather than silently loosen if mismatch. Distance and RA/declination tolerances must be specified before validation. Barycenter comparisons must use same target. No unsupported accuracy claims.
- Lunar nodes: compare independent geometric node calculation or published matching reference; demonstrate correct orientation and crossing behavior. Mean and osculating models must not be compared as equivalent.
- Lahiri: independent reference fixtures across historical and present dates, proposed 0.01-degree target under matching conventions; publish residuals and method. Until verified, sidereal fields remain null.
- Storage: interrupted run, duplicate retry, partial slot, missing range, corrupted row, month rollover, JSONL/CSV parity, stable manifest hashes, second run at same cutoff produces no diff.
- Workflow: manual smoke test, subsequent scheduled run, no-op commit test, denied push and recovery test in disposable repository or mock. Do not claim actual GitHub success before observing it.

## 12. Licensing and provenance

MIT for original source code, subject to dependency obligations. Skyfield MIT, NumPy BSD and jplephem MIT: verify exact installed versions' notices. JPL kernel terms and derived data redistribution rights must be reviewed and recorded before publishing dataset under CC0 (or an appropriate alternative). NASA affiliation does not automatically prove all upstream assets are unrestricted. Credit NASA/JPL, kernel and reference publication, Skyfield, and sources of mathematical conventions. Do not redistribute kernel by default. No Swiss Ephemeris code or dependency; no commercial astrology API. Do not copy a third-party implementation with incompatible license. Include no personal emails, secrets or private data. State lack of affiliation/endorsement.

## 13. Implementation milestones and acceptance

1. Scaffold package, CLI, schema, dependency lock, kernel cache and source provenance. Pass real physical-body smoke test.
2. Implement tropical engine and node model, validate against independent references; document accuracy limitations.
3. Implement deterministic storage, monthly partitions, manifest and backfill; tests pass with simulated missed hours.
4. Implement GitHub Actions and PR CI. Provide owner setup commands, verify first manual run and a scheduled run after deployment. Do not block local development on unavailable GitHub credentials.
5. Implement independently sourced Lahiri and Vedic classifications; enable only after validation. If unresolved, release astronomy-only preview with explicit nulls and limitations.
6. Complete README with install, CLI, data access, examples generated from actual engine, methodology, citations, limitations, license, contribution and maintenance instructions.

Definition of done: valid 12-body snapshot after node validation, all physical coordinates verified against independent fixtures, no duplicated timestamps, recovery after missed schedules, JSONL/CSV parity, repeat runs idempotent, documented licenses, tests and CI passing, observed autonomous commit after repository setup. A complete Vedic-ready release additionally requires validated Lahiri and classifications. Report any unmet criterion explicitly.

Future roadmap: historical datasets, GitHub Pages visualization, conjunctions and motion events, optional location-specific Panchang (separate methodology), PyPI package, FastAPI service and Flutter client. None required for MVP.

## 14. References

- Skyfield planetary kernels: https://rhodesmill.org/skyfield/planets.html
- Skyfield API / reference frames: https://rhodesmill.org/skyfield/api.html
- Skyfield lunar node crossing API: https://rhodesmill.org/skyfield/almanac.html
- Skyfield instantaneous node discussion (technical context, independently verify): https://github.com/skyfielders/python-skyfield/issues/556
- Skyfield source and license: https://github.com/skyfielders/python-skyfield
- NASA JPL Horizons: https://ssd.jpl.nasa.gov/horizons/
- JPL kernel directory: https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/
- GitHub workflow syntax: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- GitHub scheduled events: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule

## 15. Owner decisions and known blockers

Working name OpenGraha, quarter-hour dataset, hourly commits, Python 3.12, geometric osculating nodes and proposed MIT/CC0 split are design defaults, not confirmed owner choices. Repository owner/name and actual creation, branch permissions, first run, kernel checksum, independent validation fixtures, and verified Lahiri definition/redistribution terms remain to be resolved during implementation. This specification is not a tested codebase. Do not claim guaranteed uninterrupted automation or certified astronomical accuracy.
