# OpenGraha

OpenGraha is an astronomy-first, reproducible planetary ephemeris dataset generator. It calculates apparent geocentric positions on a fixed UTC grid using Skyfield and a verified JPL `de440s.bsp` kernel.

The project separates astronomical calculations from traditional astrological conventions. It does not generate horoscopes, make predictions, or claim that astrology predicts real-world outcomes scientifically.

## Current status

The working MVP includes:

- Real Skyfield/JPL calculations for the Sun, Moon, planets and Pluto
- Geometric osculating ascending and descending lunar nodes (Rahu and Ketu)
- Tropical longitude, ecliptic latitude, distance, right ascension, declination and motion
- Gzip-compressed JSON Lines and CSV history partitions, plus readable snapshots and manifests
- Quarter-hour backfill and bounded missing-range synchronization
- JSON Schemas, unit tests and GitHub Actions CI/update workflows

Sidereal/Lahiri fields are currently marked `unvalidated` and remain null. Independent NASA JPL Horizons comparison fixtures and a reviewed Lahiri definition are required before a Vedic-ready release.

## Requirements

- Python 3.12 or newer
- Network access for the initial JPL kernel download
- A verified kernel SHA-256 in `config.toml`

## Installation

```bash
python -m pip install -e ".[dev]"
```

The kernel is cached under `.cache/opengraha/` and is not committed to the repository. Historical partitions use gzip compression so monthly files remain small enough for a practical Git repository.

## CLI

Calculate one UTC slot:

```bash
python -m opengraha calculate --at 2026-12-29T00:00:00Z
```

Generate an inclusive-start, exclusive-end UTC range:

```bash
python -m opengraha backfill \
  --from 2026-01-01T00:00:00Z \
  --to 2026-01-02T00:00:00Z \
  --output data
```

Validate stored JSONL data:

```bash
python -m opengraha validate --data-dir data
```

Preview synchronization without changing files:

```bash
python -m opengraha sync --config config.toml --dry-run
```

Run the test and lint suites:

```bash
pytest -q
ruff check .
```

`sync` reads existing JSONL or compressed JSONL records, finds the oldest missing quarter-hour slot, processes at most the configured batch size, and writes deterministic `.jsonl.gz`/`.csv.gz` monthly partitions plus `latest.json` and `manifest.json`. It is designed to be safe to retry after a scheduler outage.

Historical files are gzip streams. Downloaders should decompress them before parsing; for example, Python can use `gzip.open(url_or_file, "rt")` after downloading the file. `latest.json` remains uncompressed for simple consumers.

## Data conventions

- Timestamps are UTC RFC 3339 values ending in `Z`.
- `jd_tt` is the Julian date on Terrestrial Time.
- The observer is Earth center, JPL target 399.
- Physical-body coordinates use apparent geocentric true ecliptic/equinox of date.
- Speeds use a centered five-minute difference and circular longitude subtraction.
- Node distances and physical RA/declination are null because Rahu and Ketu are mathematical points.
- Null sidereal fields indicate an unvalidated model, not zero values.

See [docs/METHODOLOGY.md](docs/METHODOLOGY.md), [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md), and the schemas under `schemas/` for details.

## Automation

`.github/workflows/update-data.yml` is configured for hourly scheduled updates at minute 15 UTC and manual dispatch. It uses a concurrency lock, verifies the cached kernel, validates generated data, and commits only dataset files. Repository settings must permit the default-branch Actions token to write contents before scheduled publication can work.

## Licensing and provenance

Source code is released under the MIT license. Skyfield, NumPy and jplephem retain their own licenses. The JPL kernel and any derived dataset require upstream provenance and redistribution review before a final data license is declared. See [DATA_LICENSE.md](DATA_LICENSE.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

OpenGraha is independent and is not affiliated with or endorsed by NASA, JPL or the Skyfield project.

