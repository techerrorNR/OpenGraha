from datetime import timedelta
from .ayanamsha import unvalidated
from .coordinates import circular_delta, format_utc, motion, normalize_degrees
from .ephemeris import TARGETS
from .lunar_nodes import ascending_node_longitude
from skyfield.framelib import ecliptic_frame

def _record(eph, dt, body_id, schema_version, model_version):
    ts = eph.timescale.from_datetime(dt)
    observer = eph.planets[399]
    earth = observer
    target_id, representation, body_type = TARGETS[body_id]
    target = eph.planets[target_id]
    astrometric = earth.at(ts).observe(target).apparent()
    ecliptic = astrometric.frame_latlon(ecliptic_frame)
    lat, lon, distance = ecliptic
    ra, dec, _ = astrometric.radec()
    before = _longitude(eph, dt - timedelta(minutes=5), target_id)
    after = _longitude(eph, dt + timedelta(minutes=5), target_id)
    speed = circular_delta(after, before) / (10 / 1440)
    result = {"schema_version": schema_version, "model_version": model_version, "timestamp_utc": format_utc(dt),
              "jd_tt": float(ts.tt), "body_id": body_id, "body_type": body_type, "target_id": target_id,
              "target_representation": representation, "tropical_longitude_deg": normalize_degrees(lon.degrees),
              "ecliptic_latitude_deg": float(lat.degrees), "distance_au": float(distance.au),
              "ra_deg": normalize_degrees(ra.hours * 15), "declination_deg": float(dec.degrees),
              "tropical_speed_deg_day": float(speed), "tropical_motion": motion(speed)}
    result.update(unvalidated())
    return result

def _longitude(eph, dt, target_id):
    t = eph.timescale.from_datetime(dt)
    apparent = eph.planets[399].at(t).observe(eph.planets[target_id]).apparent()
    return apparent.frame_latlon(ecliptic_frame)[0].degrees

def calculate_slot(eph, dt, schema_version, model_version):
    records = [_record(eph, dt, body, schema_version, model_version) for body in TARGETS]
    rahu = _node_record(eph, dt, "rahu", schema_version, model_version)
    ketu = _node_record(eph, dt, "ketu", schema_version, model_version)
    records.extend((rahu, ketu))
    return records

def _node_longitude(eph, dt):
    ts = eph.timescale.from_datetime(dt)
    relative = eph.planets[399].at(ts).observe(eph.planets[301])
    return ascending_node_longitude(relative.position.au, relative.velocity.au_per_d, ecliptic_frame.rotation_at(ts))

def _node_record(eph, dt, body_id, schema_version, model_version):
    before = _node_longitude(eph, dt - timedelta(minutes=5))
    current = _node_longitude(eph, dt)
    after = _node_longitude(eph, dt + timedelta(minutes=5))
    if body_id == "ketu":
        before, current, after = (before + 180) % 360, (current + 180) % 360, (after + 180) % 360
    speed = circular_delta(after, before) / (10 / 1440)
    result = {"schema_version": schema_version, "model_version": model_version,
              "timestamp_utc": format_utc(dt), "jd_tt": float(eph.timescale.from_datetime(dt).tt),
              "body_id": body_id, "body_type": "lunar_node", "target_id": None,
              "target_representation": "geometric_osculating", "tropical_longitude_deg": current,
              "ecliptic_latitude_deg": 0.0, "distance_au": None, "ra_deg": None,
              "declination_deg": None, "tropical_speed_deg_day": float(speed),
              "tropical_motion": motion(speed)}
    result.update(unvalidated())
    return result

