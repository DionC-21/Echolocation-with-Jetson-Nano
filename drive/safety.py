"""Decide whether the strip of floor in front of the vehicle is safe to enter.

The strip is as wide as the vehicle and reaches `stop_cm` ahead of the sonar
head. "Ahead" is `heading_deg`, measured like a bearing: 0 is the platform's
zero mark.
"""

import math
from enum import Enum

from mapping.scan import Scan


class Path(Enum):
    CLEAR = "clear"        # looked ahead, every echo there is beyond the stop distance
    BLOCKED = "blocked"    # something is inside the strip
    UNKNOWN = "unknown"    # a direction ahead gave no echo, or was never measured


def off_heading_deg(bearing_deg: float, heading_deg: float) -> float:
    """Angle between a bearing and the heading, from 0 to 180."""
    return abs((bearing_deg - heading_deg + 180) % 360 - 180)


def check_path(scan: Scan, stop_cm: float, half_width_cm: float,
               heading_deg: float = 0) -> Path:
    """Judge the strip ahead. Only CLEAR means it is safe to drive.

    No echo is not proof of open space (a slanted wall can bounce the sound
    away), so a silent direction ahead gives UNKNOWN, never CLEAR.
    """
    if stop_cm <= 0 or half_width_cm <= 0:
        raise ValueError("stop_cm and half_width_cm must be above 0")
    # Directions that leave the strip through its far end count as "ahead".
    ahead_deg = math.degrees(math.atan2(half_width_cm, stop_cm))
    looked_ahead = False
    for x_cm, y_cm in scan.points:
        off = off_heading_deg(math.degrees(math.atan2(y_cm, x_cm)), heading_deg)
        distance = math.hypot(x_cm, y_cm)
        forward = distance * math.cos(math.radians(off))
        sideways = distance * math.sin(math.radians(off))
        if 0 <= forward <= stop_cm and sideways <= half_width_cm:
            return Path.BLOCKED
        looked_ahead = looked_ahead or off <= ahead_deg
    if any(off_heading_deg(bearing, heading_deg) <= ahead_deg
           for bearing in scan.no_echo_bearings):
        return Path.UNKNOWN
    return Path.CLEAR if looked_ahead else Path.UNKNOWN
