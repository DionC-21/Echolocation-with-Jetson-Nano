"""A pretend Arduino: makes the lines sonar_scanner.ino would send.

The sonar head sits inside a rectangular room that can hold box-shaped
obstacles. For each servo step the three sensors "measure" the distance to
the nearest wall or box they face, and the result is written in the same text format as the real sketch: sensor,angle,distance_cm
"""

import math
from dataclasses import dataclass
from typing import Iterator, Optional, Tuple

# These match the constants in arduino/sonar_scanner/sonar_scanner.ino.
NUM_SENSORS = 3
SENSOR_OFFSET_DEG = 120
ANGLE_MIN = 0
ANGLE_MAX = 180
ANGLE_STEP = 5
MAX_RANGE_CM = 25000 // 58    # the sketch stops listening after 25000 microseconds


@dataclass(frozen=True)
class Box:
    """A box-shaped obstacle on the floor, with its sides along x and y."""

    x_cm: float        # corner nearest the room's (0, 0) corner
    y_cm: float
    width_cm: float    # size along x
    depth_cm: float    # size along y

    def contains(self, x_cm: float, y_cm: float) -> bool:
        """True when the point is inside the box or on its edge."""
        return (self.x_cm <= x_cm <= self.x_cm + self.width_cm
                and self.y_cm <= y_cm <= self.y_cm + self.depth_cm)

    def ray_hit_cm(self, from_x: float, from_y: float,
                   dx: float, dy: float) -> Optional[float]:
        """Distance along a ray from (from_x, from_y) to this box, or None if it misses.

        (dx, dy) is the ray's direction with length 1. The ray is inside the
        box only while it is between both x sides and both y sides at once.
        """
        near, far = 0.0, math.inf
        for start, step, low, high in (
                (from_x, dx, self.x_cm, self.x_cm + self.width_cm),
                (from_y, dy, self.y_cm, self.y_cm + self.depth_cm)):
            if abs(step) < 1e-9:
                if not low <= start <= high:
                    return None    # moving alongside the box, never between its sides
                continue
            t1, t2 = (low - start) / step, (high - start) / step
            near = max(near, min(t1, t2))
            far = min(far, max(t1, t2))
        return near if near <= far else None


@dataclass(frozen=True)
class Room:
    """A room with walls at x = 0, x = width, y = 0 and y = depth, plus boxes."""

    width_cm: float = 300.0
    depth_cm: float = 200.0
    head_x_cm: float = 150.0    # where the sonar head stands in the room
    head_y_cm: float = 100.0
    boxes: Tuple[Box, ...] = ()    # obstacles standing in the room

    def __post_init__(self):
        if not (0 < self.head_x_cm < self.width_cm and 0 < self.head_y_cm < self.depth_cm):
            raise ValueError("the sonar head must be inside the room")
        if any(box.contains(self.head_x_cm, self.head_y_cm) for box in self.boxes):
            raise ValueError("the sonar head cannot be inside a box")

    def distance_cm(self, bearing_deg: float) -> int:
        """Whole cm from the head to the nearest wall or box this way (0 = too far)."""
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
        for box in self.boxes:
            hit = box.ray_hit_cm(self.head_x_cm, self.head_y_cm, dx, dy)
            if hit is not None:
                hits.append(hit)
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


def serial_lines(room: Room, steps: int, heading_deg: float = 0) -> Iterator[str]:
    """Yield "READY", then three reading lines for each of `steps` servo steps.

    `heading_deg` is how far the whole platform is turned in the room.
    """
    yield "READY"
    angles = sweep_angles()
    for _ in range(steps):
        angle = next(angles)
        for sensor in range(NUM_SENSORS):
            bearing = (angle + SENSOR_OFFSET_DEG * sensor) % 360
            yield f"{sensor},{angle},{room.distance_cm(heading_deg + bearing)}"
