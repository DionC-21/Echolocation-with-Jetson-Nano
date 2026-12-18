"""A pretend Arduino: makes the lines sonar_scanner.ino would send.

The sonar head sits inside an empty rectangular room. For each servo step the
three sensors "measure" the distance to the wall they face, and the result is
written in the same text format as the real sketch: sensor,angle,distance_cm
"""

import math
from dataclasses import dataclass
from typing import Iterator

# These match the constants in arduino/sonar_scanner/sonar_scanner.ino.
NUM_SENSORS = 3
SENSOR_OFFSET_DEG = 120
ANGLE_MIN = 0
ANGLE_MAX = 180
ANGLE_STEP = 5
MAX_RANGE_CM = 25000 // 58    # the sketch stops listening after 25000 microseconds


@dataclass(frozen=True)
class Room:
    """An empty room with walls at x = 0, x = width, y = 0 and y = depth."""

    width_cm: float = 300.0
    depth_cm: float = 200.0
    head_x_cm: float = 150.0    # where the sonar head stands in the room
    head_y_cm: float = 100.0

    def __post_init__(self):
        if not (0 < self.head_x_cm < self.width_cm and 0 < self.head_y_cm < self.depth_cm):
            raise ValueError("the sonar head must be inside the room")

    def distance_cm(self, bearing_deg: float) -> int:
        """Whole cm from the head to the wall in this direction (0 = too far)."""
        theta = math.radians(bearing_deg)
        dx, dy = math.cos(theta), math.sin(theta)
        hits = []
        if dx > 1e-9:
            hits.append((self.width_cm - self.head_x_cm) / dx)
        elif dx < -1e-9:
            hits.append(-self.head_x_cm / dx)
        if dy > 1e-9:
            hits.append((self.depth_cm - self.head_y_cm) / dy)
        elif dy < -1e-9:
            hits.append(-self.head_y_cm / dy)
        cm = int(min(hits))
        return cm if cm <= MAX_RANGE_CM else 0


def sweep_angles() -> Iterator[int]:
    """Servo angles in the order the sketch visits them: up, back, repeat."""
    angle, direction = ANGLE_MIN, 1
    while True:
        yield angle
        angle += direction * ANGLE_STEP
        if angle >= ANGLE_MAX:
            angle, direction = ANGLE_MAX, -1
        if angle <= ANGLE_MIN:
            angle, direction = ANGLE_MIN, 1


def serial_lines(room: Room, steps: int) -> Iterator[str]:
    """Yield "READY", then three reading lines for each of `steps` servo steps."""
    yield "READY"
    angles = sweep_angles()
    for _ in range(steps):
        angle = next(angles)
        for sensor in range(NUM_SENSORS):
            bearing = (angle + SENSOR_OFFSET_DEG * sensor) % 360
            yield f"{sensor},{angle},{room.distance_cm(bearing)}"
