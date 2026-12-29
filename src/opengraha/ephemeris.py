from dataclasses import dataclass
from pathlib import Path
import hashlib
from skyfield.api import load, load_file

TARGETS = {
    "sun": (10, "center", "star"), "moon": (301, "center", "satellite"),
    "mercury": (199, "center", "planet"), "venus": (299, "center", "planet"),
    "mars": (4, "barycenter", "planet"), "jupiter": (5, "barycenter", "planet"),
    "saturn": (6, "barycenter", "planet"), "uranus": (7, "barycenter", "planet"),
    "neptune": (8, "barycenter", "planet"), "pluto": (9, "barycenter", "dwarf_planet"),
}

@dataclass
class Ephemeris:
    planets: object
    timescale: object
    kernel_sha256: str
    kernel_name: str

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def load_ephemeris(cache_dir: Path, name: str, url: str, expected_sha256: str) -> Ephemeris:
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / name
    if not path.exists():
        if not expected_sha256:
            raise RuntimeError("kernel_sha256 is required before downloading an ephemeris kernel")
        load(url, filename=str(path), reload=False)
    actual = sha256(path)
    if expected_sha256 and actual.lower() != expected_sha256.lower():
        raise RuntimeError(f"kernel checksum mismatch: expected {expected_sha256}, got {actual}")
    return Ephemeris(load_file(str(path)), load.timescale(), actual, name)

