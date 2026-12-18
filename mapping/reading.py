"""Parse the serial lines sent by arduino/sonar_scanner.

Each reading is one line of text: <sensor>,<angle>,<distance_cm>
Example: "0,45,120" is sensor 0, servo at 45 degrees, echo from 120 cm.
"""

from dataclasses import dataclass
from typing import Optional

NUM_SENSORS = 3        # sensors on the platform, numbered 0 to 2
MAX_ANGLE_DEG = 180    # the servo turns from 0 to 180 degrees


@dataclass(frozen=True)
class Reading:
    """One distance measurement from one sensor."""

    sensor: int
    angle: int
    distance_cm: int

    @property
    def has_echo(self) -> bool:
        """False when the sensor heard nothing (the sketch sends 0)."""
        return self.distance_cm > 0


def parse_line(line: str) -> Optional[Reading]:
    """Return the Reading in one serial line, or None if it is not a reading.

    Lines such as "READY", blank lines and lines damaged in transit give
    None, so a caller can skip them and keep reading.
    """
    parts = line.strip().split(",")
    if len(parts) != 3:
        return None
    try:
        sensor, angle, distance_cm = (int(part) for part in parts)
    except ValueError:
        return None
    if not 0 <= sensor < NUM_SENSORS:
        return None
    if not 0 <= angle <= MAX_ANGLE_DEG:
        return None
    if distance_cm < 0:
        return None
    return Reading(sensor, angle, distance_cm)
