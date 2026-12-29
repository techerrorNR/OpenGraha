# OpenGraha

OpenGraha is an astronomy-first, reproducible planetary ephemeris dataset generator. The initial preview uses Skyfield with a verified JPL `de440s.bsp` kernel and produces apparent geocentric tropical coordinates. It does not make scientific claims about astrological predictions.

## Status

The calculation engine, geometric osculating lunar nodes, deterministic partitions, manifest, bounded sync and CI scaffold are implemented. Sidereal/Lahiri fields remain explicitly `unvalidated` and null. Independent Horizons and Lahiri comparison fixtures remain release blockers.

## Usage

```bash
python -m pip install -e ".[dev]"
python -m opengraha calculate --at 2026-12-29T00:00:00Z
python -m opengraha backfill --from 2026-01-01T00:00:00Z --to 2026-01-02T00:00:00Z --output data
python -m opengraha validate --data-dir data
python -m opengraha sync --config config.toml --dry-run
pytest -q
```

The backfill range is inclusive at the start and exclusive at the end, and must align to the configured UTC interval. `sync` processes the oldest missing range in bounded batches and is safe to retry. Kernel provenance and licensing must be reviewed before redistributing generated data.

