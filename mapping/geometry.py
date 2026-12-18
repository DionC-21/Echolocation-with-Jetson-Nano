"""Work out where each sonar reading points and where the echo came from.

Bearings are in degrees, measured from the platform's zero mark. Points are
in centimeters with the sonar head at (0, 0): +x runs along the zero mark and
bearings grow counter-clockwise when seen from above.
"""

import math
from typing import Optional, Tuple

from mapping.reading import Reading

SENSOR_OFFSET_DEG = 120    # angle between neighboring sensors on the platform


def bearing_deg(sensor: int, angle: int) -> int:
    """Direction a sensor faces (0-359) when the servo is at `angle`."""
    return (angle + SENSOR_OFFSET_DEG * sensor) % 360


def to_point(reading: Reading) -> Optional[Tuple[float, float]]:
    """Return the (x, y) spot in cm that an echo came from.

    Gives None when the reading has no echo, because there is no object to
    place on the map.
    """
    if not reading.has_echo:
        return None
    theta = math.radians(bearing_deg(reading.sensor, reading.angle))
    x = reading.distance_cm * math.cos(theta)
    y = reading.distance_cm * math.sin(theta)
    return (x, y)
