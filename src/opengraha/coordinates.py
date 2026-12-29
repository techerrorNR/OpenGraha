from datetime import datetime, timezone
import math

def normalize_degrees(value: float) -> float:
    return value % 360.0

def circular_delta(after: float, before: float) -> float:
    return (after - before + 180.0) % 360.0 - 180.0

def parse_utc(value: str) -> datetime:
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("timestamp must include a timezone offset")
    return dt.astimezone(timezone.utc)

def format_utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def motion(speed: float, tolerance: float = 1e-5) -> str:
    if speed > tolerance:
        return "direct"
    if speed < -tolerance:
        return "retrograde"
    return "stationary"

def finite_or_none(value):
    return None if value is None else float(value) if math.isfinite(float(value)) else None

