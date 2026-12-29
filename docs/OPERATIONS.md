# Operations

The scheduled writer uses a verified kernel checksum and bounded backfill. The CLI reads raw JSONL as the source of truth, processes the oldest missing range, and rewrites deterministic generated partitions plus a manifest. GitHub Actions adds a concurrency lock; push conflicts fail safely and can be retried. Never add credentials or force-push generated data.

