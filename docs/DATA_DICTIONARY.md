# Data dictionary

Each record is one body at one UTC grid time. History is stored as gzip-compressed UTF-8 JSONL and CSV partitions (`.jsonl.gz` and `.csv.gz`). See `schemas/record.schema.json` for machine-readable constraints. Null sidereal fields mean the model is unvalidated, not zero.

