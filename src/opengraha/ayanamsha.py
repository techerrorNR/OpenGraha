"""Sidereal conversion boundary.

Lahiri is deliberately unavailable until its mathematical source, epoch and
independent comparison fixtures are reviewed. This prevents an unverified
constant from being presented as Vedic-ready data.
"""

def unvalidated() -> dict:
    return {"ayanamsha_model": None, "ayanamsha_deg": None, "sidereal_status": "unvalidated",
            "sidereal_longitude_deg": None, "sidereal_speed_deg_day": None, "sidereal_motion": None,
            "rashi": None, "nakshatra": None, "pada": None}

