import numpy as np
from .coordinates import normalize_degrees

def ascending_node_longitude(relative_position, relative_velocity, ecliptic_rotation):
    r = np.asarray(ecliptic_rotation) @ np.asarray(relative_position)
    v = np.asarray(ecliptic_rotation) @ np.asarray(relative_velocity)
    h = np.cross(r, v)
    k = np.array([0.0, 0.0, 1.0])
    n = np.cross(k, h)
    return normalize_degrees(np.degrees(np.arctan2(n[1], n[0])))

