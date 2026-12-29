import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from .config import load_config
from .coordinates import parse_utc
from .ephemeris import load_ephemeris
from .generator import calculate_slot
from .storage import read_records, validate_records, write_partitions

def main(argv=None):
    parser = argparse.ArgumentParser(prog="opengraha")
    sub = parser.add_subparsers(dest="command", required=True)
    calc = sub.add_parser("calculate")
    calc.add_argument("--at", required=True)
    calc.add_argument("--config", default="config.toml")
    back = sub.add_parser("backfill")
    back.add_argument("--from", dest="start", required=True)
    back.add_argument("--to", dest="end", required=True)
    back.add_argument("--output", default="data")
    back.add_argument("--config", default="config.toml")
    sync = sub.add_parser("sync")
    sync.add_argument("--config", default="config.toml")
    sync.add_argument("--dry-run", action="store_true")
    val = sub.add_parser("validate")
    val.add_argument("--data-dir", default="data")
    args = parser.parse_args(argv)
    if args.command == "validate":
        records = []
        for path in Path(args.data_dir).glob("history/**/*.jsonl"):
            records.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines())
        validate_records(records)
        print(f"valid: {len(records)} records")
        return 0
    config = load_config(args.config)
    eph = load_ephemeris(config.cache_dir, config.kernel_name, config.kernel_url, config.kernel_sha256)
    if args.command == "calculate":
        dt = parse_utc(args.at)
        print(json.dumps(calculate_slot(eph, dt, config.schema_version, config.model_version), indent=2))
        return 0
    if args.command == "backfill":
        start, end = parse_utc(args.start), parse_utc(args.end)
        if end <= start:
            raise SystemExit("--to must be after --from")
        records = []
        current = start
        while current < end:
            if current.minute % config.interval_minutes or current.second or current.microsecond:
                raise SystemExit("range must align to the configured UTC grid")
            records.extend(calculate_slot(eph, current, config.schema_version, config.model_version))
            current += timedelta(minutes=config.interval_minutes)
        validate_records(records)
        write_partitions(records, Path(args.output))
        print(f"generated {len(records)} records")
        return 0
    if args.command == "sync":
        if args.dry_run:
            print("dry-run: no data changes")
            return 0
        now = datetime.now(timezone.utc)
        cutoff = now.replace(minute=(now.minute // config.interval_minutes) * config.interval_minutes, second=0, microsecond=0)
        records = read_records(config.data_dir)
        existing = {(r["timestamp_utc"], r["body_id"]): r for r in records}
        slots = {r["timestamp_utc"] for r in records}
        current = parse_utc(config.start_utc)
        while current <= cutoff and current.isoformat().replace("+00:00", "Z") in slots:
            current += timedelta(minutes=config.interval_minutes)
        generated = 0
        limit = timedelta(days=config.maximum_batch_days)
        deadline = min(cutoff, current + limit)
        while current <= deadline:
            timestamp = current.isoformat().replace("+00:00", "Z")
            if timestamp not in slots:
                for record in calculate_slot(eph, current, config.schema_version, config.model_version):
                    existing[(timestamp, record["body_id"])] = record
                generated += 1
            current += timedelta(minutes=config.interval_minutes)
        merged = list(existing.values())
        validate_records(merged)
        write_partitions(merged, config.data_dir)
        print(f"generated {generated} slots; total records {len(merged)}")
        return 0

