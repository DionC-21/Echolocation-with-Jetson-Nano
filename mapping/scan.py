"""Collect a stream of serial lines into one scan.

A scan keeps the two things a map needs: the x, y points where echoes came
from, and the directions where no echo came back. Lines that are not
readings (such as "READY") are counted and skipped.
"""

from dataclasses import dataclass, field
from typing import Iterable, List, Tuple

from mapping.geometry import bearing_deg, to_point
from mapping.reading import parse_line


@dataclass
class Scan:
    """What a batch of serial lines told us about the surroundings."""

    points: List[Tuple[float, float]] = field(default_factory=list)
    no_echo_bearings: List[int] = field(default_factory=list)
    skipped: int = 0    # lines that were not readings

    @property
    def readings(self) -> int:
        """How many valid readings went into this scan."""
        return len(self.points) + len(self.no_echo_bearings)


def read_scan(lines: Iterable[str]) -> Scan:
    """Build a Scan from serial lines, for example an open file."""
    scan = Scan()
    for line in lines:
        reading = parse_line(line)
        if reading is None:
            scan.skipped += 1
            continue
        point = to_point(reading)
        if point is None:
            # No echo does not mean empty space, so remember the direction.
            scan.no_echo_bearings.append(bearing_deg(reading.sensor, reading.angle))
        else:
            scan.points.append(point)
    return scan
