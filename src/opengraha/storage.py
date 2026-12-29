import csv
import gzip
import hashlib
import json
from pathlib import Path

FIELDS = ["schema_version", "model_version", "timestamp_utc", "jd_tt", "body_id", "body_type", "target_id", "target_representation", "tropical_longitude_deg", "ecliptic_latitude_deg", "distance_au", "ra_deg", "declination_deg", "tropical_speed_deg_day", "tropical_motion", "ayanamsha_model", "ayanamsha_deg", "sidereal_status", "sidereal_longitude_deg", "sidereal_speed_deg_day", "sidereal_motion", "rashi", "nakshatra", "pada"]
BODY_ORDER = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "rahu", "ketu", "uranus", "neptune", "pluto"]

def sort_records(records):
    order = {body: index for index, body in enumerate(BODY_ORDER)}
    return sorted(records, key=lambda r: (r["timestamp_utc"], order.get(r["body_id"], 999)))

def read_records(root: Path):
    records = []
    history = root / "history"
    paths = list(history.glob("**/*.jsonl.gz")) + list(history.glob("**/*.jsonl")) if history.exists() else []
    for path in paths:
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8") as fh:
            records.extend(json.loads(line) for line in fh if line.strip())
    validate_records(records)
    return records

def write_partitions(records, root: Path):
    records = sort_records(records)
    grouped = {}
    for record in records:
        key = record["timestamp_utc"][:7].replace("-", "/")
        grouped.setdefault(key, []).append(record)
    for key, group in grouped.items():
        folder = root / "history" / key[:4]
        folder.mkdir(parents=True, exist_ok=True)
        stem = folder / key[5:]
        jsonl_path = stem.with_suffix(".jsonl.gz")
        csv_path = stem.with_suffix(".csv.gz")
        # Remove the legacy uncompressed partition when migrating it.
        for legacy in (stem.with_suffix(".jsonl"), stem.with_suffix(".csv")):
            if legacy.exists():
                legacy.unlink()
        with gzip.open(jsonl_path, "wt", encoding="utf-8", newline="\n", compresslevel=9) as fh:
            for record in group:
                fh.write(json.dumps(record, sort_keys=False, separators=(",", ":"), allow_nan=False) + "\n")
        with gzip.open(csv_path, "wt", encoding="utf-8", newline="", compresslevel=9) as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(group)
    if records:
        latest_ts = records[-1]["timestamp_utc"]
        latest = {"schema_version": records[-1]["schema_version"], "model_version": records[-1]["model_version"], "timestamp_utc": latest_ts, "ephemeris": {}, "reference_frame": "true ecliptic/equinox of date", "observer": "Earth center (399)", "records": [r for r in records if r["timestamp_utc"] == latest_ts]}
        (root / "latest.json").write_text(json.dumps(latest, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    manifest_files = []
    for path in sorted((root / "history").glob("**/*")) if (root / "history").exists() else ():
        if path.is_file() and path.suffix == ".gz":
            manifest_files.append({"path": str(path.relative_to(root)).replace("\\", "/"), "sha256": _file_hash(path)})
    (root / "manifest.json").write_text(json.dumps({"schema_version": records[-1]["schema_version"] if records else "1.0", "model_version": records[-1]["model_version"] if records else None, "interval_minutes": 15, "latest_complete_slot": records[-1]["timestamp_utc"] if records else None, "record_count": len(records), "files": manifest_files}, indent=2) + "\n", encoding="utf-8")

def _file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def validate_records(records):
    seen = set()
    for record in records:
        key = (record["timestamp_utc"], record["body_id"])
        if key in seen:
            raise ValueError(f"duplicate record: {key}")
        seen.add(key)
        for field in FIELDS:
            if field not in record:
                raise ValueError(f"missing field: {field}")
        for field in ("tropical_longitude_deg", "ecliptic_latitude_deg", "tropical_speed_deg_day"):
            if not isinstance(record[field], (int, float)):
                raise ValueError(f"non-numeric field: {field}")

