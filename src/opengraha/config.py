from dataclasses import dataclass
from pathlib import Path
import os
import tomllib

@dataclass(frozen=True)
class Config:
    data_dir: Path
    cache_dir: Path
    interval_minutes: int
    start_utc: str
    maximum_batch_days: int
    kernel_name: str
    kernel_url: str
    kernel_sha256: str
    schema_version: str
    model_version: str

def load_config(path: str | Path = "config.toml") -> Config:
    with open(path, "rb") as fh:
        raw = tomllib.load(fh)
    values = {k: os.environ.get(f"OPENGRAHA_{k.upper()}", v) for k, v in raw.items()}
    return Config(data_dir=Path(values["data_dir"]), cache_dir=Path(values["cache_dir"]),
                  interval_minutes=int(values["interval_minutes"]), start_utc=values["start_utc"],
                  maximum_batch_days=int(values["maximum_batch_days"]), kernel_name=values["kernel_name"],
                  kernel_url=values["kernel_url"], kernel_sha256=values["kernel_sha256"],
                  schema_version=values["schema_version"], model_version=values["model_version"])

