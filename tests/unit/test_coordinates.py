import pytest
from opengraha.coordinates import circular_delta, motion, normalize_degrees, parse_utc

def test_wrap_and_delta():
    assert normalize_degrees(360.1) == pytest.approx(.1)
    assert circular_delta(.1, 359.9) == pytest.approx(.2)

def test_motion_and_timezone():
    assert motion(-1) == "retrograde"
    assert parse_utc("2026-12-29T00:00:00+05:30").hour == 18
    with pytest.raises(ValueError):
        parse_utc("2026-12-29T00:00:00")

