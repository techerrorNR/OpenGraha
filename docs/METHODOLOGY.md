# Methodology

Physical bodies use Skyfield's `earth.at(t).observe(target).apparent().frame_latlon(ecliptic_frame)` with Earth center 399 and apparent ecliptic/equinox of date. Speeds use a centered five-minute difference and circular longitude subtraction. TT Julian date is recorded as `jd_tt`. Values are serialized without NaN or infinity.

Rahu and Ketu, sidereal conversion and Vedic classifications are not enabled in this preview. No approximate fallback is used when the kernel is unavailable.

